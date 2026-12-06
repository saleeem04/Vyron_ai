import platform
import psutil

from app.tools.tool import Tool


class SystemInfoTool(Tool):

    @property
    def name(self):

        return "system_info"

    @property
    def description(self):

        return (
            "Returns information about the computer "
            "running Vyron, including the operating "
            "system, CPU, CPU cores, RAM, and Python version."
        )

    def execute(self, **kwargs):

        system = platform.system()
        release = platform.release()
        version = platform.version()

        processor = platform.processor()

        cpu_count = psutil.cpu_count(
            logical=True
        )

        physical_cores = psutil.cpu_count(
            logical=False
        )

        memory = psutil.virtual_memory()

        total_ram_gb = (
            memory.total
            / (1024 ** 3)
        )

        python_version = platform.python_version()

        return {
            "operating_system": (
                f"{system} {release}"
            ),
            "os_version": version,
            "processor": processor,
            "logical_cpu_cores": cpu_count,
            "physical_cpu_cores": physical_cores,
            "total_ram_gb": round(
                total_ram_gb,
                2
            ),
            "python_version": python_version
        }