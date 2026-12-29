"""Repeat the C-library benchmark and save the individual wait4 counters."""
from datetime import UTC, datetime
from importlib import import_module
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

measure = import_module("measure-public")
source, baseline, fixed, trial, output = [Path(arg).resolve() for arg in sys.argv[1:]]
compilers = {"baseline": baseline, "fixed": fixed, "trial": trial}
order = (("baseline", "fixed", "trial"), ("trial", "fixed", "baseline"))
cgroup_dir = Path("/sys/fs/cgroup")


class CapturedWait:
    """Expose the same os functions and retain the observed rusage."""

    def __getattr__(self, name):
        return getattr(os, name)

    def wait4(self, pid, options):
        result = os.wait4(pid, options)
        usage = result[2]
        self.resources = {"user_s": usage.ru_utime, "sys_s": usage.ru_stime,
                          "peak_rss_kib": usage.ru_maxrss,
                          "major_faults": usage.ru_majflt,
                          "minor_faults": usage.ru_minflt,
                          "voluntary_switches": usage.ru_nvcsw,
                          "involuntary_switches": usage.ru_nivcsw}
        return result


def cgroup():
    names = ("cpu.max", "cpu.stat", "cpu.pressure", "memory.max", "memory.events")
    return {name: (cgroup_dir / name).read_text().strip()
            for name in names if (cgroup_dir / name).is_file()}


with output.open("x") as stream:
    for number, versions in enumerate(order, start=1):
        for version in versions:
            capture = CapturedWait()
            measure.os = capture
            before = cgroup()
            started = datetime.now(UTC).isoformat()
            with TemporaryDirectory(dir=output.parent) as temp:
                result, diagnostic = measure.execute(
                    (compilers[version], "--emit-c-library", "lib", source), Path(temp)
                )
            row = {"version": version, "repeat": number, "started_utc": started,
                   "finished_utc": datetime.now(UTC).isoformat(),
                   "affinity": sorted(os.sched_getaffinity(0)),
                   "cgroup_before": before, "cgroup_after": cgroup(),
                   **result, **capture.resources}
            stream.write(json.dumps(row) + "\n")
            stream.flush()
            assert result["outcome"] == "accept", diagnostic
            print(version, number, capture.resources, flush=True)
