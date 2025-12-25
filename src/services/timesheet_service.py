import json
import logging
from datetime import datetime
from typing import Dict, Any, Optional
import httpx
from src.config import Config

logger = logging.getLogger(__name__)


class TimesheetService:
    """Service class for handling timesheet API interactions"""

    def __init__(self):
        self.api_url = Config.TIMESHEET_API_URL
        self.cookie = Config.TIMESHEET_COOKIE
        self.default_project_id = Config.DEFAULT_PROJECT_ID
        self.default_employee_id = Config.DEFAULT_EMPLOYEE_ID
        self.default_type_of_log = Config.DEFAULT_TYPE_OF_LOG
        self.default_ooo_reason_id = Config.DEFAULT_OOO_REASON_ID
        self.default_total_mins = Config.DEFAULT_TOTAL_MINS

    def submit_timesheet(
        self,
        work_description: str,
        total_mins: int,
        on_duty_date: str,
        project_id: Optional[str] = None,
        employee_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Submit timesheet entry to the API

        Args:
            work_description: Description of work done
            total_mins: Total minutes worked (required)
            on_duty_date: Date in DD-MM-YYYY format (required)
            project_id: Project ID (default from config)
            employee_id: Employee ID (default from config)

        Returns:
            API response with success status and data
        """
        try:
            # Use defaults if not provided
            project_id = project_id or self.default_project_id
            employee_id = employee_id or self.default_employee_id

            # Prepare request data
            data = {
                "projectId": project_id,
                "onDutyDate": on_duty_date,
                "typeOfLog": self.default_type_of_log,
                "oooReasonId": self.default_ooo_reason_id,
                "employeeId": employee_id,
                "workDescription": work_description,
                "totalMins": total_mins,
            }

            headers = {
                "Content-Type": "application/json",
                "Cookie": self.cookie,
                "User-Agent": "TimesheetFiller/1.0",
            }

            logger.info(f"Submitting timesheet: {json.dumps(data, indent=2)}")

            # Make API request
            with httpx.Client(timeout=30.0) as client:
                response = client.post(self.api_url, json=data, headers=headers)

                # Log response details
                logger.info(f"API Response Status: {response.status_code}")
                logger.info(f"API Response Headers: {dict(response.headers)}")

                response.raise_for_status()

                # Try to parse JSON response
                try:
                    result = response.json()
                except json.JSONDecodeError:
                    result = {"raw_response": response.text}

                logger.info(
                    f"Timesheet submission successful: {json.dumps(result, indent=2)}"
                )

                return {
                    "success": True,
                    "message": "Timesheet submitted successfully",
                    "data": result,
                    "submitted_data": data,
                }

        except httpx.HTTPStatusError as e:
            logger.error(
                f"HTTP error submitting timesheet: {e.response.status_code} - {e.response.text}"
            )
            return {
                "success": False,
                "message": f"HTTP error: {e.response.status_code}",
                "data": {"error": e.response.text},
                "submitted_data": data if "data" in locals() else None,
            }
        except httpx.RequestError as e:
            logger.error(f"Request error submitting timesheet: {str(e)}")
            return {
                "success": False,
                "message": f"Request error: {str(e)}",
                "data": None,
                "submitted_data": data if "data" in locals() else None,
            }
        except Exception as e:
            logger.error(f"Unexpected error submitting timesheet: {str(e)}")
            return {
                "success": False,
                "message": f"Unexpected error: {str(e)}",
                "data": None,
                "submitted_data": data if "data" in locals() else None,
            }

    def validate_work_description(self, work_description: str) -> Dict[str, Any]:
        """
        Validate work description before submission

        Args:
            work_description: Work description to validate

        Returns:
            Validation result
        """
        if not work_description or not work_description.strip():
            return {"valid": False, "message": "Work description cannot be empty"}

        if len(work_description.strip()) < 10:
            return {
                "valid": False,
                "message": "Work description should be at least 10 characters long",
            }

        return {"valid": True, "message": "Work description is valid"}

    def format_work_description(self, work_description: str) -> str:
        """
        Format work description for better readability

        Args:
            work_description: Raw work description

        Returns:
            Formatted work description
        """
        # Remove extra whitespace and normalize
        formatted = " ".join(work_description.split())

        # Capitalize first letter
        if formatted:
            formatted = formatted[0].upper() + formatted[1:]

        return formatted

    def get_total_mins(self, from_time: str, to_time: str) -> int:
        """
        Calculate total minutes between from_time and to_time

        Args:
            from_time: Start time (e.g., "10:00", "morning", "9:30 AM")
            to_time: End time (e.g., "18:00", "evening", "6:30 PM")

        Returns:
            Total minutes between the times
        """
        try:
            # Parse from_time
            from_minutes = self._parse_time_to_minutes(from_time)

            # Parse to_time
            to_minutes = self._parse_time_to_minutes(to_time)

            # Calculate difference
            if to_minutes >= from_minutes:
                total_mins = to_minutes - from_minutes
            else:
                # Handle overnight shifts (e.g., 22:00 to 06:00)
                total_mins = (24 * 60 - from_minutes) + to_minutes

            logger.info(
                f"Calculated total minutes: {from_time} to {to_time} = {total_mins} minutes"
            )
            return total_mins

        except Exception as e:
            logger.error(f"Error calculating total minutes: {str(e)}")
            # Return default 9 hours (540 minutes) if calculation fails
            return self.default_total_mins

    def _parse_time_to_minutes(self, time_str: str) -> int:
        """
        Parse time string to minutes since midnight

        Args:
            time_str: Time string (e.g., "10:00", "morning", "9:30 AM", "evening")

        Returns:
            Minutes since midnight
        """
        time_str = time_str.lower().strip()

        # Handle common time periods
        time_periods = {
            "morning": 9 * 60,  # 9:00 AM
            "forenoon": 10 * 60,  # 10:00 AM
            "noon": 12 * 60,  # 12:00 PM
            "afternoon": 14 * 60,  # 2:00 PM
            "evening": 18 * 60,  # 6:00 PM
            "night": 22 * 60,  # 10:00 PM
            "midnight": 0,  # 12:00 AM
        }

        if time_str in time_periods:
            return time_periods[time_str]

        # Handle specific times like "10:00", "9:30 AM", etc.
        import re
        from datetime import datetime

        # Pattern for HH:MM format
        hh_mm_pattern = r"^(\d{1,2}):(\d{2})$"
        match = re.match(hh_mm_pattern, time_str)
        if match:
            hours = int(match.group(1))
            minutes = int(match.group(2))
            return hours * 60 + minutes

        # Pattern for HH:MM AM/PM format
        am_pm_pattern = r"^(\d{1,2}):(\d{2})\s*(am|pm)$"
        match = re.match(am_pm_pattern, time_str)
        if match:
            hours = int(match.group(1))
            minutes = int(match.group(2))
            period = match.group(3)

            # Convert to 24-hour format
            if period == "pm" and hours != 12:
                hours += 12
            elif period == "am" and hours == 12:
                hours = 0

            return hours * 60 + minutes

        # Pattern for just hours like "10", "9 AM", etc.
        hour_pattern = r"^(\d{1,2})\s*(am|pm)?$"
        match = re.match(hour_pattern, time_str)
        if match:
            hours = int(match.group(1))
            period = match.group(2)

            # Convert to 24-hour format
            if period == "pm" and hours != 12:
                hours += 12
            elif period == "am" and hours == 12:
                hours = 0

            return hours * 60

        # If no pattern matches, try to parse with datetime
        try:
            # Try common formats
            formats = [
                "%H:%M",  # 14:30
                "%I:%M %p",  # 2:30 PM
                "%I %p",  # 2 PM
                "%H",  # 14
            ]

            for fmt in formats:
                try:
                    time_obj = datetime.strptime(time_str, fmt)
                    return time_obj.hour * 60 + time_obj.minute
                except ValueError:
                    continue

        except Exception:
            pass

        # If all parsing fails, raise error
        raise ValueError(f"Unable to parse time: {time_str}")

    def parse_date(self, date_str: str) -> str:
        """
        Parse date string to DD-MM-YYYY format

        Args:
            date_str: Date string (e.g., "today", "yesterday", "2025-07-20", "20-07-2025")

        Returns:
            Date in DD-MM-YYYY format
        """
        date_str = date_str.lower().strip()

        # Handle relative dates
        if date_str == "today":
            return datetime.now().strftime("%d-%m-%Y")
        elif date_str == "yesterday":
            from datetime import timedelta

            yesterday = datetime.now() - timedelta(days=1)
            return yesterday.strftime("%d-%m-%Y")
        elif date_str == "tomorrow":
            from datetime import timedelta

            tomorrow = datetime.now() + timedelta(days=1)
            return tomorrow.strftime("%d-%m-%Y")

        # Handle specific dates
        try:
            # Try different date formats
            formats = [
                "%Y-%m-%d",  # 2025-07-20
                "%d-%m-%Y",  # 20-07-2025
                "%m/%d/%Y",  # 07/20/2025
                "%d/%m/%Y",  # 20/07/2025
            ]

            for fmt in formats:
                try:
                    date_obj = datetime.strptime(date_str, fmt)
                    return date_obj.strftime("%d-%m-%Y")
                except ValueError:
                    continue

        except Exception:
            pass

        # If parsing fails, return today's date
        logger.warning(f"Unable to parse date: {date_str}, using today's date")
        return datetime.now().strftime("%d-%m-%Y")
