import psutil

from app.tools.tool import Tool


class BatteryTool(Tool):

    @property
    def name(self):
        return "battery"

    @property
    def description(self):
        return (
            "Returns the computer's battery information, "
            "including battery percentage, charging "
            "status, and estimated remaining time."
        )

    def execute(self, **kwargs):

        battery = psutil.sensors_battery()

        if battery is None:
            return {
                "available": False,
                "message": (
                    "No battery detected. "
                    "The computer may be a desktop "
                    "or battery information may "
                    "be unavailable."
                )
            }

        percentage = round(
            battery.percent,
            1
        )

        plugged_in = battery.power_plugged

        if plugged_in:
            charging_status = "Plugged in"
        else:
            charging_status = "On battery"

        if battery.secsleft == psutil.POWER_TIME_UNLIMITED:
            remaining_time = "Unlimited"

        elif battery.secsleft == psutil.POWER_TIME_UNKNOWN:
            remaining_time = "Unknown"

        else:
            hours = battery.secsleft // 3600
            minutes = (
                battery.secsleft % 3600
            ) // 60

            remaining_time = (
                f"{hours} hours "
                f"{minutes} minutes"
            )

        return {
            "available": True,
            "battery_percentage": percentage,
            "charging_status": charging_status,
            "plugged_in": plugged_in,
            "remaining_time": remaining_time
        }