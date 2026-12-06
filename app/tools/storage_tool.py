import psutil

from app.tools.tool import Tool


class StorageTool(Tool):

    @property
    def name(self):
        return "storage"

    @property
    def description(self):
        return (
            "Returns information about the computer's "
            "disk storage, including total, used, "
            "and available space."
        )

    def execute(self, **kwargs):

        partitions = psutil.disk_partitions()

        storage_info = []

        for partition in partitions:

            try:
                usage = psutil.disk_usage(
                    partition.mountpoint
                )

                total_gb = (
                    usage.total
                    / (1024 ** 3)
                )

                used_gb = (
                    usage.used
                    / (1024 ** 3)
                )

                free_gb = (
                    usage.free
                    / (1024 ** 3)
                )

                storage_info.append({
                    "drive": partition.mountpoint,
                    "total_gb": round(
                        total_gb,
                        2
                    ),
                    "used_gb": round(
                        used_gb,
                        2
                    ),
                    "free_gb": round(
                        free_gb,
                        2
                    )
                })

            except PermissionError:
                continue

        return storage_info