import unittest
from unittest.mock import patch

from . import asr_resource_diagnostics as diagnostic


class ASRResourceDiagnosticTests(unittest.TestCase):
    def test_kernel_memory_counters_safe_no_transcription(self):
        fixtures = {
            "/sys/fs/cgroup/memory.events": "low 0\nhigh 3\nmax 6\noom 2\noom_kill 2\n",
            "/sys/fs/cgroup/memory.max": "8589934592",
            "/sys/fs/cgroup/memory.current": "110000000",
            "/sys/fs/cgroup/memory.peak": "8540000000",
            "/proc/meminfo": "MemTotal: 16000000 kB\nMemAvailable: 2500000 kB\n",
        }
        with patch.object(diagnostic, "_read", side_effect=lambda p: fixtures.get(p, "")):
            r = diagnostic.audio_asr_runtime_diagnostics()
        self.assertEqual(r["cgroupMemoryLimitBytes"], 8589934592)
        self.assertEqual(r["cgroupCounters"]["oom_kill"], 2)
        self.assertEqual(r["cgroupCounters"]["oom"], 2)
        self.assertEqual(r["cgroupMemoryPeakBytes"], 8540000000)
        self.assertEqual(r["hostMemAvailableBytes"], 2500000 * 1024)
        self.assertFalse(r["startedTranscription"])
        self.assertFalse(r["readMedia"])
        self.assertFalse(r["sideEffects"])
        self.assertEqual("NONE_CONTAINER_WIDE_COUNTERS_ONLY", r["taskAttribution"])

    def test_missing_kernel_counters_do_not_create_false_oom(self):
        with patch.object(diagnostic, "_read", return_value=""):
            r = diagnostic.audio_asr_runtime_diagnostics()
        self.assertEqual(r["cgroupCounters"], {})
        self.assertIsNone(r["cgroupMemoryLimitBytes"])
        self.assertIsNone(r["hostMemAvailableBytes"])

    def test_refuse_negative_or_non_numeric_cgroup_limits(self):
        self.assertIsNone(diagnostic._number("max"))
        self.assertIsNone(diagnostic._number("-1"))
        self.assertEqual(diagnostic._number("123"), 123)
        self.assertEqual(diagnostic._events("oom_kill 3\nweird XX"), {"oom_kill": 3})


if __name__ == "__main__":
    unittest.main()
