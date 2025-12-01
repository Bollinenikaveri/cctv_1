"""Scan scheduling engine using APScheduler."""

import logging
from datetime import datetime, timedelta
from typing import Optional, List
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.jobstores.base import JobLookupError

from models.scheduled_scan import ScheduledScanDocument
from modules.scan_runner_extended import run_scheduled_scan
from core.db import get_database

logger = logging.getLogger(__name__)

# Global scheduler instance
scheduler: Optional[AsyncIOScheduler] = None


def get_scheduler() -> AsyncIOScheduler:
    """Get or create the global scheduler instance."""
    global scheduler
    if scheduler is None:
        scheduler = AsyncIOScheduler()
    return scheduler


async def initialize_scheduler():
    """Initialize and start the scheduler, loading existing schedules."""
    global scheduler
    scheduler = get_scheduler()
    
    if not scheduler.running:
        scheduler.start()
        logger.info("✅ Scheduler started successfully")
    
    # Load existing active schedules from database
    await load_schedules_from_db()


async def shutdown_scheduler():
    """Shutdown the scheduler gracefully."""
    global scheduler
    if scheduler and scheduler.running:
        scheduler.shutdown(wait=True)
        logger.info("✅ Scheduler shutdown successfully")


async def load_schedules_from_db():
    """Load all active schedules from database and add them to scheduler."""
    try:
        schedules = await ScheduledScanDocument.find(
            ScheduledScanDocument.is_active == True
        ).to_list()
        
        for schedule in schedules:
            try:
                await add_schedule_to_scheduler(schedule)
                logger.info(f"Loaded schedule: {schedule.name} ({schedule.schedule_id})")
            except Exception as e:
                logger.error(f"Failed to load schedule {schedule.schedule_id}: {e}")
        
        logger.info(f"✅ Loaded {len(schedules)} active schedules")
    except Exception as e:
        logger.error(f"Failed to load schedules from database: {e}")


async def add_schedule_to_scheduler(schedule: ScheduledScanDocument):
    """Add a schedule to the APScheduler."""
    scheduler = get_scheduler()
    
    try:
        # Create CRON trigger
        trigger = CronTrigger.from_crontab(schedule.cron_expression)
        
        # Add job to scheduler
        scheduler.add_job(
            func=execute_scheduled_scan,
            trigger=trigger,
            id=schedule.schedule_id,
            name=schedule.name,
            kwargs={"schedule_id": schedule.schedule_id},
            replace_existing=True,
        )
        
        logger.info(f"Added schedule to scheduler: {schedule.name}")
        
    except Exception as e:
        logger.error(f"Failed to add schedule to scheduler: {e}")
        raise


async def remove_schedule_from_scheduler(schedule_id: str):
    """Remove a schedule from the APScheduler."""
    scheduler = get_scheduler()
    
    try:
        scheduler.remove_job(schedule_id)
        logger.info(f"Removed schedule from scheduler: {schedule_id}")
    except JobLookupError:
        logger.warning(f"Schedule not found in scheduler: {schedule_id}")


async def execute_scheduled_scan(schedule_id: str):
    """Execute a scheduled scan."""
    logger.info(f"Executing scheduled scan: {schedule_id}")
    
    try:
        # Get schedule from database
        schedule = await ScheduledScanDocument.find_one(
            ScheduledScanDocument.schedule_id == schedule_id
        )
        
        if not schedule:
            logger.error(f"Schedule not found: {schedule_id}")
            return
        
        if not schedule.is_active:
            logger.warning(f"Schedule is inactive: {schedule_id}")
            return
        
        # Update last run time
        schedule.last_run_time = datetime.utcnow()
        schedule.total_runs += 1
        
        # Calculate next run time
        scheduler = get_scheduler()
        job = scheduler.get_job(schedule_id)
        if job:
            schedule.next_run_time = job.next_run_time
        
        await schedule.save()
        
        # Execute the scan
        try:
            result = await run_scheduled_scan(schedule)
            schedule.successful_runs += 1
            logger.info(f"✅ Scheduled scan completed successfully: {schedule_id}")
        except Exception as e:
            schedule.failed_runs += 1
            logger.error(f"❌ Scheduled scan failed: {schedule_id} - {e}")
            raise
        finally:
            await schedule.save()
            
    except Exception as e:
        logger.error(f"Error executing scheduled scan {schedule_id}: {e}")


async def create_schedule(
    name: str,
    cron_expression: str,
    frequency: str,
    created_by: str,
    scan_parameters: dict,
    target_ip_ranges: List[str],
    camera_models: List[str] = None,
    ports: List[int] = None,
    protocols: List[str] = None,
    description: str = None,
) -> ScheduledScanDocument:
    """Create a new scheduled scan."""
    import uuid
    
    # Generate unique schedule ID
    schedule_id = f"schedule_{uuid.uuid4().hex[:12]}"
    
    # Calculate next run time from CRON expression
    trigger = CronTrigger.from_crontab(cron_expression)
    next_run = trigger.get_next_fire_time(None, datetime.utcnow())
    
    # Create schedule document
    schedule = ScheduledScanDocument(
        schedule_id=schedule_id,
        name=name,
        description=description,
        cron_expression=cron_expression,
        frequency=frequency,
        next_run_time=next_run,
        scan_parameters=scan_parameters,
        target_ip_ranges=target_ip_ranges,
        camera_models=camera_models or [],
        ports=ports or [22, 23, 80, 443, 554, 8000, 8080, 8899],
        protocols=protocols or ["HTTP", "RTSP", "ONVIF", "SSH"],
        created_by=created_by,
        is_active=True,
    )
    
    # Save to database
    await schedule.insert()
    
    # Add to scheduler
    await add_schedule_to_scheduler(schedule)
    
    logger.info(f"✅ Created new schedule: {name} ({schedule_id})")
    
    return schedule


async def update_schedule(schedule_id: str, updates: dict) -> Optional[ScheduledScanDocument]:
    """Update an existing schedule."""
    schedule = await ScheduledScanDocument.find_one(
        ScheduledScanDocument.schedule_id == schedule_id
    )
    
    if not schedule:
        return None
    
    # Update fields
    for key, value in updates.items():
        if hasattr(schedule, key):
            setattr(schedule, key, value)
    
    schedule.updated_at = datetime.utcnow()
    
    # If CRON expression changed, recalculate next run time
    if "cron_expression" in updates:
        trigger = CronTrigger.from_crontab(schedule.cron_expression)
        schedule.next_run_time = trigger.get_next_fire_time(None, datetime.utcnow())
    
    await schedule.save()
    
    # Update in scheduler
    if schedule.is_active:
        await add_schedule_to_scheduler(schedule)
    else:
        await remove_schedule_from_scheduler(schedule_id)
    
    logger.info(f"✅ Updated schedule: {schedule_id}")
    
    return schedule


async def delete_schedule(schedule_id: str) -> bool:
    """Delete a schedule."""
    schedule = await ScheduledScanDocument.find_one(
        ScheduledScanDocument.schedule_id == schedule_id
    )
    
    if not schedule:
        return False
    
    # Remove from scheduler
    await remove_schedule_from_scheduler(schedule_id)
    
    # Delete from database
    await schedule.delete()
    
    logger.info(f"✅ Deleted schedule: {schedule_id}")
    
    return True


async def get_all_schedules(created_by: Optional[str] = None) -> List[ScheduledScanDocument]:
    """Get all schedules, optionally filtered by creator."""
    query = {}
    if created_by:
        query["created_by"] = created_by
    
    schedules = await ScheduledScanDocument.find(query).to_list()
    return schedules


async def get_schedule(schedule_id: str) -> Optional[ScheduledScanDocument]:
    """Get a specific schedule by ID."""
    return await ScheduledScanDocument.find_one(
        ScheduledScanDocument.schedule_id == schedule_id
    )
