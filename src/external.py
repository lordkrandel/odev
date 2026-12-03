# ruff: file-ignore [print]

import invoke
import shutil
from pathlib import Path


class External:

    @classmethod
    def run(cls, command, pty=True, hide=None, echo=True, in_stream=None):
        if echo:
            print("$ " + command)
        return invoke.run(command, pty=pty, hide=hide, in_stream=in_stream)

    @classmethod
    def edit(cls, editor, target, pty=True, hide=None, echo=False):
        return cls.run(f"{editor} {target}", pty=pty, hide=hide, echo=echo)

    @classmethod
    def which(cls, name):
        """Check whether `name` is on PATH and marked as executable."""
        return bool(shutil.which(name))

    @classmethod
    def find(cls, pattern, path=None, maxdepth=3):
        """ Find files with certain pattern under path """
        path = Path(path).expanduser().absolute().resolve() or Path.home()
        result = cls.run(f'find "{path}" -maxdepth {maxdepth} -iname "{pattern}"', hide=True, echo=False)
        return [x.rstrip() for x in result.stdout.split('\n')]
