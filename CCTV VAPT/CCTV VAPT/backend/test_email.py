"""Test email functionality."""

import asyncio
from utils.email_utils import send_html_login_alert

async def test_email():
    """Test sending email alert."""
    try:
        print("Testing email alert...")
        await send_html_login_alert(
            email="abel.shibum@gmail.com",
            name="Test User",
            login_method="Google Sign-In (Test)"
        )
        print("✅ Email test completed!")
    except Exception as e:
        print(f"❌ Email test failed: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_email())
