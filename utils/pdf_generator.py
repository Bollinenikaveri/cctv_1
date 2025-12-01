"""
PDF Report Generator for CCTV VAPT Framework
Generates comprehensive security assessment reports
"""

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, 
    PageBreak, Image, KeepTogether
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.pdfgen import canvas
from datetime import datetime
import io
from typing import List, Dict
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend


class PDFReportGenerator:
    """Generate comprehensive VAPT PDF reports"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
        
    def _setup_custom_styles(self):
        """Define custom paragraph styles"""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#667eea'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        # Section header
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#764ba2'),
            spaceAfter=12,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        ))
        
        # Subsection header
        self.styles.add(ParagraphStyle(
            name='SubsectionHeader',
            parent=self.styles['Heading3'],
            fontSize=12,
            textColor=colors.HexColor('#667eea'),
            spaceAfter=8,
            spaceBefore=8,
            fontName='Helvetica-Bold'
        ))
        
        # Critical alert
        self.styles.add(ParagraphStyle(
            name='CriticalAlert',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.red,
            fontName='Helvetica-Bold'
        ))
        
    def generate_report(self, data: Dict, filename: str = None) -> bytes:
        """
        Generate comprehensive VAPT PDF report
        
        Args:
            data: Dictionary containing all report data
            filename: Optional output filename
            
        Returns:
            PDF file as bytes
        """
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=18
        )
        
        # Build document content
        story = []
        
        # A. Metadata Section
        story.extend(self._create_header(data.get('metadata', {})))
        story.append(Spacer(1, 0.3*inch))
        
        # Executive Summary
        story.extend(self._create_executive_summary(data.get('summary', {})))
        story.append(PageBreak())
        
        # B. Device Inventory Table
        story.extend(self._create_device_inventory(data.get('devices', [])))
        story.append(PageBreak())
        
        # C. Vulnerability Report Section
        story.extend(self._create_vulnerability_report(data.get('vulnerabilities', [])))
        story.append(PageBreak())
        
        # D. Summary Statistics
        story.extend(self._create_summary_statistics(data.get('summary', {})))
        story.append(Spacer(1, 0.3*inch))
        
        # E. Visual Elements
        if data.get('generate_charts', True):
            story.extend(self._create_visual_elements(data.get('summary', {}), data.get('devices', [])))
        
        # Recommendations
        story.append(PageBreak())
        story.extend(self._create_recommendations(data.get('devices', [])))
        
        # Build PDF
        doc.build(story, onFirstPage=self._add_page_number, onLaterPages=self._add_page_number)
        
        pdf_bytes = buffer.getvalue()
        buffer.close()
        
        return pdf_bytes
    
    def _create_header(self, metadata: Dict) -> List:
        """Create report header with metadata"""
        elements = []
        
        # Title
        title = Paragraph(
            "🛡️ CCTV Security VAPT Assessment Report",
            self.styles['CustomTitle']
        )
        elements.append(title)
        elements.append(Spacer(1, 0.2*inch))
        
        # Metadata table
        report_date = metadata.get('report_date', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        input_source = metadata.get('input_source', 'N/A')
        scan_type = metadata.get('scan_type', 'Dataset Upload')
        
        meta_data = [
            ['Report Generated:', report_date],
            ['Scan Type:', scan_type],
            ['Input Source:', input_source],
            ['Report Version:', '2.0']
        ]
        
        meta_table = Table(meta_data, colWidths=[2*inch, 4*inch])
        meta_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f0f2f6')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 0), (-1, -1), [colors.white, colors.HexColor('#f9fafb')])
        ]))
        
        elements.append(meta_table)
        
        return elements
    
    def _create_executive_summary(self, summary: Dict) -> List:
        """Create executive summary section"""
        elements = []
        
        elements.append(Paragraph("Executive Summary", self.styles['SectionHeader']))
        elements.append(Spacer(1, 0.1*inch))
        
        # Key metrics
        total_devices = summary.get('total_devices', 0)
        total_vulns = summary.get('total_vulnerabilities', 0)
        critical_count = summary.get('critical_count', 0)
        high_count = summary.get('high_count', 0)
        avg_risk = summary.get('average_risk_score', 0)
        
        summary_text = f"""
        This report presents a comprehensive security assessment of {total_devices} CCTV/DVR devices. 
        A total of {total_vulns} vulnerabilities were identified, including {critical_count} critical 
        and {high_count} high-severity issues. The average risk score across all devices is {avg_risk:.1f}/100.
        """
        
        if critical_count > 0:
            summary_text += f"""<br/><br/>
            <font color="red"><b>⚠️ CRITICAL ALERT:</b> {critical_count} device(s) require immediate attention 
            due to critical vulnerabilities that pose severe security risks.</font>
            """
        
        elements.append(Paragraph(summary_text, self.styles['Normal']))
        elements.append(Spacer(1, 0.2*inch))
        
        # Quick stats table
        stats_data = [
            ['Metric', 'Count', 'Status'],
            ['Total Devices', str(total_devices), '✓'],
            ['Total Vulnerabilities', str(total_vulns), '⚠️' if total_vulns > 0 else '✓'],
            ['Critical Severity', str(critical_count), '🔴' if critical_count > 0 else '✓'],
            ['High Severity', str(high_count), '🟠' if high_count > 0 else '✓'],
            ['Medium Severity', str(summary.get('medium_count', 0)), '🟡'],
            ['Low Severity', str(summary.get('low_count', 0)), '🟢']
        ]
        
        stats_table = Table(stats_data, colWidths=[2.5*inch, 1.5*inch, 1*inch])
        stats_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e5e7eb'))
        ]))
        
        elements.append(stats_table)
        
        return elements
    
    def _create_device_inventory(self, devices: List[Dict]) -> List:
        """Create device inventory table"""
        elements = []
        
        elements.append(Paragraph("Device Inventory", self.styles['SectionHeader']))
        elements.append(Spacer(1, 0.1*inch))
        
        if not devices:
            elements.append(Paragraph("No devices found.", self.styles['Normal']))
            return elements
        
        # Sort by risk score (descending)
        sorted_devices = sorted(devices, key=lambda x: x.get('risk_score', 0), reverse=True)
        
        # Table header
        table_data = [['IP Address', 'Manufacturer', 'Model', 'Firmware', 'Risk Score', 'Status']]
        
        # Add device rows
        for device in sorted_devices[:50]:  # Limit to 50 devices for PDF size
            ip = device.get('ip_address', 'N/A')
            manufacturer = device.get('manufacturer', 'Unknown')
            model = device.get('model', 'Unknown')
            firmware = device.get('firmware', 'Unknown')
            risk_score = device.get('risk_score', 0)
            
            # Determine status based on risk score
            if risk_score >= 80:
                status = '🔴 Critical'
            elif risk_score >= 60:
                status = '🟠 High'
            elif risk_score >= 40:
                status = '🟡 Medium'
            else:
                status = '🟢 Low'
            
            table_data.append([
                ip,
                manufacturer[:20],
                model[:20],
                firmware[:15],
                str(risk_score),
                status
            ])
        
        # Create table
        col_widths = [1.2*inch, 1.2*inch, 1.2*inch, 1*inch, 0.7*inch, 1*inch]
        device_table = Table(table_data, colWidths=col_widths, repeatRows=1)
        device_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f9fafb')])
        ]))
        
        elements.append(device_table)
        
        if len(sorted_devices) > 50:
            elements.append(Spacer(1, 0.1*inch))
            elements.append(Paragraph(
                f"Note: Showing top 50 devices out of {len(sorted_devices)} total devices.",
                self.styles['Normal']
            ))
        
        return elements
    
    def _create_vulnerability_report(self, vulnerabilities: List[Dict]) -> List:
        """Create detailed vulnerability report for each device"""
        elements = []
        
        elements.append(Paragraph("Vulnerability Details", self.styles['SectionHeader']))
        elements.append(Spacer(1, 0.1*inch))
        
        if not vulnerabilities:
            elements.append(Paragraph("No vulnerabilities found.", self.styles['Normal']))
            return elements
        
        # Group vulnerabilities by device
        device_vulns = {}
        for vuln in vulnerabilities:
            device_ip = vuln.get('device_ip', 'Unknown')
            if device_ip not in device_vulns:
                device_vulns[device_ip] = []
            device_vulns[device_ip].append(vuln)
        
        # Create section for each device (limit to top 10 highest risk)
        sorted_devices = sorted(device_vulns.items(), 
                              key=lambda x: len(x[1]), reverse=True)[:10]
        
        for device_ip, vulns in sorted_devices:
            # Device header
            elements.append(Paragraph(
                f"Device: {device_ip}",
                self.styles['SubsectionHeader']
            ))
            
            # Vulnerability table for this device
            vuln_data = [['CVE ID', 'Severity', 'CVSS', 'Description']]
            
            for vuln in vulns[:20]:  # Limit to 20 vulns per device
                cve_id = vuln.get('cve_id', 'N/A')
                severity = vuln.get('severity', 'UNKNOWN')
                cvss = vuln.get('cvss_score', 0)
                description = vuln.get('description', 'No description')[:60]
                
                vuln_data.append([
                    cve_id,
                    severity,
                    str(cvss),
                    description
                ])
            
            vuln_table = Table(vuln_data, colWidths=[1.2*inch, 1*inch, 0.6*inch, 3.5*inch])
            vuln_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#764ba2')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 9),
                ('FONTSIZE', (0, 1), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#faf5ff')])
            ]))
            
            elements.append(vuln_table)
            elements.append(Spacer(1, 0.2*inch))
        
        if len(device_vulns) > 10:
            elements.append(Paragraph(
                f"Note: Showing top 10 devices with most vulnerabilities. Total: {len(device_vulns)} devices.",
                self.styles['Normal']
            ))
        
        return elements
    
    def _create_summary_statistics(self, summary: Dict) -> List:
        """Create summary statistics section"""
        elements = []
        
        elements.append(Paragraph("Summary Statistics", self.styles['SectionHeader']))
        elements.append(Spacer(1, 0.1*inch))
        
        # Severity distribution
        severity_data = [
            ['Severity Level', 'Count', 'Percentage'],
            ['Critical', str(summary.get('critical_count', 0)), 
             f"{summary.get('critical_percentage', 0):.1f}%"],
            ['High', str(summary.get('high_count', 0)), 
             f"{summary.get('high_percentage', 0):.1f}%"],
            ['Medium', str(summary.get('medium_count', 0)), 
             f"{summary.get('medium_percentage', 0):.1f}%"],
            ['Low', str(summary.get('low_count', 0)), 
             f"{summary.get('low_percentage', 0):.1f}%"]
        ]
        
        severity_table = Table(severity_data, colWidths=[2*inch, 1.5*inch, 1.5*inch])
        severity_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f9fafb')])
        ]))
        
        elements.append(severity_table)
        elements.append(Spacer(1, 0.2*inch))
        
        # Highest risk device
        highest_risk = summary.get('highest_risk_device', {})
        if highest_risk:
            elements.append(Paragraph("Highest Risk Device:", self.styles['SubsectionHeader']))
            risk_text = f"""
            IP Address: {highest_risk.get('ip', 'N/A')}<br/>
            Risk Score: {highest_risk.get('risk_score', 0)}/100<br/>
            Vulnerabilities: {highest_risk.get('vuln_count', 0)}<br/>
            Manufacturer: {highest_risk.get('manufacturer', 'Unknown')}
            """
            elements.append(Paragraph(risk_text, self.styles['Normal']))
        
        return elements
    
    def _create_visual_elements(self, summary: Dict, devices: List[Dict]) -> List:
        """Create charts and visual elements"""
        elements = []
        
        elements.append(PageBreak())
        elements.append(Paragraph("Visual Analysis", self.styles['SectionHeader']))
        elements.append(Spacer(1, 0.1*inch))
        
        # 1. Severity Distribution Pie Chart
        try:
            severity_chart = self._create_severity_pie_chart(summary)
            if severity_chart:
                elements.append(Image(severity_chart, width=4*inch, height=3*inch))
                elements.append(Spacer(1, 0.2*inch))
        except Exception as e:
            print(f"Error creating severity chart: {e}")
        
        # 2. Risk Score Distribution Bar Chart
        try:
            risk_chart = self._create_risk_distribution_chart(devices)
            if risk_chart:
                elements.append(Image(risk_chart, width=5*inch, height=3*inch))
                elements.append(Spacer(1, 0.2*inch))
        except Exception as e:
            print(f"Error creating risk chart: {e}")
        
        return elements
    
    def _create_severity_pie_chart(self, summary: Dict) -> io.BytesIO:
        """Create pie chart for vulnerability severity distribution"""
        critical = summary.get('critical_count', 0)
        high = summary.get('high_count', 0)
        medium = summary.get('medium_count', 0)
        low = summary.get('low_count', 0)
        
        if critical + high + medium + low == 0:
            return None
        
        labels = []
        sizes = []
        colors_list = []
        
        if critical > 0:
            labels.append(f'Critical ({critical})')
            sizes.append(critical)
            colors_list.append('#dc2626')
        if high > 0:
            labels.append(f'High ({high})')
            sizes.append(high)
            colors_list.append('#f97316')
        if medium > 0:
            labels.append(f'Medium ({medium})')
            sizes.append(medium)
            colors_list.append('#eab308')
        if low > 0:
            labels.append(f'Low ({low})')
            sizes.append(low)
            colors_list.append('#22c55e')
        
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.pie(sizes, labels=labels, autopct='%1.1f%%', colors=colors_list, startangle=90)
        ax.set_title('Vulnerability Severity Distribution', fontsize=14, fontweight='bold')
        
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight')
        buffer.seek(0)
        plt.close()
        
        return buffer
    
    def _create_risk_distribution_chart(self, devices: List[Dict]) -> io.BytesIO:
        """Create bar chart for risk score distribution"""
        if not devices:
            return None
        
        # Categorize devices by risk score
        risk_categories = {'Critical (80-100)': 0, 'High (60-79)': 0, 
                          'Medium (40-59)': 0, 'Low (0-39)': 0}
        
        for device in devices:
            risk_score = device.get('risk_score', 0)
            if risk_score >= 80:
                risk_categories['Critical (80-100)'] += 1
            elif risk_score >= 60:
                risk_categories['High (60-79)'] += 1
            elif risk_score >= 40:
                risk_categories['Medium (40-59)'] += 1
            else:
                risk_categories['Low (0-39)'] += 1
        
        fig, ax = plt.subplots(figsize=(7, 4))
        categories = list(risk_categories.keys())
        counts = list(risk_categories.values())
        colors_list = ['#dc2626', '#f97316', '#eab308', '#22c55e']
        
        bars = ax.bar(categories, counts, color=colors_list)
        ax.set_ylabel('Number of Devices', fontsize=11)
        ax.set_title('Device Risk Score Distribution', fontsize=14, fontweight='bold')
        ax.set_ylim(0, max(counts) * 1.2 if max(counts) > 0 else 1)
        
        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{int(height)}', ha='center', va='bottom', fontsize=10)
        
        plt.xticks(rotation=15, ha='right')
        plt.tight_layout()
        
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight')
        buffer.seek(0)
        plt.close()
        
        return buffer
    
    def _create_recommendations(self, devices: List[Dict]) -> List:
        """Create recommendations section"""
        elements = []
        
        elements.append(Paragraph("Security Recommendations", self.styles['SectionHeader']))
        elements.append(Spacer(1, 0.1*inch))
        
        # General recommendations
        recommendations = [
            "1. <b>Immediate Actions:</b>",
            "   • Patch all devices with critical vulnerabilities within 24 hours",
            "   • Change all default passwords immediately",
            "   • Disable unnecessary services and ports",
            "",
            "2. <b>Short-term (1-2 weeks):</b>",
            "   • Update firmware on all devices to latest versions",
            "   • Implement network segmentation for CCTV devices",
            "   • Enable encryption (HTTPS/RTSPS) where available",
            "   • Configure firewall rules to restrict access",
            "",
            "3. <b>Long-term (1-3 months):</b>",
            "   • Establish regular vulnerability scanning schedule",
            "   • Implement intrusion detection systems",
            "   • Create incident response procedures",
            "   • Conduct security awareness training",
            "   • Replace end-of-life devices",
            "",
            "4. <b>Best Practices:</b>",
            "   • Use strong, unique passwords for each device",
            "   • Disable UPnP and other auto-discovery protocols",
            "   • Regularly review and audit device configurations",
            "   • Maintain inventory of all CCTV devices",
            "   • Monitor for suspicious network activity"
        ]
        
        for rec in recommendations:
            elements.append(Paragraph(rec, self.styles['Normal']))
        
        elements.append(Spacer(1, 0.3*inch))
        
        # Contact info
        footer_text = """
        <i>For questions or assistance with implementing these recommendations, 
        please contact your security team or IT department.</i>
        """
        elements.append(Paragraph(footer_text, self.styles['Normal']))
        
        return elements
    
    def _add_page_number(self, canvas, doc):
        """Add page numbers to each page"""
        page_num = canvas.getPageNumber()
        text = f"Page {page_num}"
        canvas.saveState()
        canvas.setFont('Helvetica', 9)
        canvas.drawRightString(7.5*inch, 0.5*inch, text)
        canvas.restoreState()
