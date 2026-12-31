"""Copy the complete staged plans before the comparison in an isolated build."""
from pathlib import Path
import sys

target = Path(sys.argv[1]) / 'src' / 'main.c'
source = target.read_text()
anchor = '''            emitted = fclose(stage) == 0 && emitted;
        }
        if (!emitted)
            result = report_error("V0-C-OUTPUT", "failed to stage Checked-C",'''
observation = r'''            emitted = fclose(stage) == 0 && emitted;
        }
        const char *capture = getenv("F2656_CAPTURE");
        if (capture && emitted) {
            char name[1024];
            const int n = snprintf(name, sizeof(name), "%s/path-%zu.c", capture, i);
            FILE *saved = n > 0 && (size_t)n < sizeof(name) ? fopen(name, "wb") : NULL;
            bool captured = false;
            if (saved) {
                captured = fwrite(text, 1, size, saved) == size;
                captured = fclose(saved) == 0 && captured;
            }
            fprintf(stderr, "F2656 stage=%zu evidence=%u bytes=%zu captured=%u\n",
                    i, (unsigned)evidence, size, (unsigned)captured);
        }
        if (!emitted)
            result = report_error("V0-C-OUTPUT", "failed to stage Checked-C",'''
assert source.count(anchor) == 1
target.write_text(source.replace(anchor, observation))
