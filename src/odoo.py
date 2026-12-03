# ruff: file-ignore [print]

import os
import signal
import subprocess
from contextlib import suppress
from tempfile import NamedTemporaryFile

import invoke

from external import External
from pathlib import Path


class Odoo(External):

    @classmethod
    def banner(cls, **kwargs):
        locals
        workspace = kwargs.get('workspace')
        bin_path = kwargs.get('bin_path')
        venv_path = kwargs.get('venv_path')
        modules = kwargs.get('modules')
        options = kwargs.get('options')
        mode = kwargs.get('mode')
        stop = kwargs.get('stop')
        demo = kwargs.get('demo')
        do_autoinstall = kwargs.get('do_autoinstall')

        addons_path = ",".join(str(x) for x in (workspace.addons_path or []))
        upgrade_path = ",".join(str(x) for x in (workspace.upgrade_path or []))
        base_path = Path(bin_path).absolute().parent
        print(f"{80 * '-'}")
        print("Odoo starting...")
        print(f"    Odoo: {bin_path}/odoo-bin")
        if workspace:
            print(f"    addons_path:  {addons_path}")
            print(f"    upgrade_path: {upgrade_path}")
            print(f"    extra_config: {workspace.extra_config}")
            print(f"    database: {workspace.db_name}")
        print(f"    Virtualenv: {Path(venv_path).relative_to(base_path)}")
        if modules:
            print(f"    Modules: {modules}")
        if options:
            print(f"    Options: {options}")
        if mode:
            print(f"    Mode: {mode}")
        if stop:
            print(f"    Stop: {stop}")
        print(f"    Demo data: {demo}")
        print(f"    Autoinstall: {do_autoinstall}")
        print(f"{80 * '-'}")

    @classmethod
    def get_demo_option(cls, demo):
        return not demo and "--without-demo=1" or "--without-demo=0"

    @classmethod
    def start(
        cls,
        project,
        workspace,
        modules=None,
        options=None,
        mode=None,
        pty=False,
        demo=False,
        do_autoinstall=False,
        stop=False,
        in_stream=None,
        env_vars=None,
    ):
        project_path = Path(project.path)
        bin_path = project_path / 'odoo'
        venv_path = project_path / workspace.venv_path

        options = options or ''
        mode = mode or ''
        env_vars = env_vars or ''
        stop = "--stop-after-init" if stop else ''
        do_autoinstall_str = '' if do_autoinstall else '--skip-auto-install'

        if modules:
            modules_str = ','.join(modules)
            modules = f"-i {modules_str}"
        elif modules is None:
            modules_str = ','.join(workspace.modules)
            modules = f"-i {modules_str}"
        else:
            modules = ""

        cls.banner(
            bin_path=bin_path,
            venv_path=venv_path,
            modules=modules,
            options=options,
            mode=mode,
            demo=demo,
            stop=stop,
            workspace=workspace,
            do_autoinstall=do_autoinstall,
        )

        extra_config = {
            "addons_path": ",".join(str(project_path / x) for x in (workspace.addons_path or [])),
            "upgrade_path": ",".join(str(project_path / x) for x in (workspace.upgrade_path or [])),
            "db_name": workspace.db_name or 'odoo',
            "http_interface": "0.0.0.0",
            **workspace.extra_config,
        }

        with NamedTemporaryFile(mode='w+', delete=False, delete_on_close=False, encoding='utf-8') as tfile:
            tfile.write("[options]\n")
            for k, v in (extra_config or {}).items():
                tfile.write(f"{k}={v}\n")
            tfile.close()
            context = invoke.Context()
            with context.cd(bin_path):
                venv_script_path = project_path / Path(workspace.venv_path) / 'bin' / 'activate'
                command = (
                    f'source {venv_script_path}'
                    ' && '
                    f' {env_vars} {bin_path}/odoo-bin'
                    f' {mode}'
                    f' {cls.get_demo_option(demo)}'
                    f' -c {tfile.name}'
                    f' {modules}'
                    f' {stop}'
                    f' {options}'
                    f' {do_autoinstall_str}'
                )
                print(command)
                proc = subprocess.Popen(command, shell=True, start_new_session=True)
                try:
                    return proc.wait()
                except KeyboardInterrupt:
                    print(" - KeyboardInterrupt", flush=True)
                    with suppress(ProcessLookupError):
                        os.killpg(proc.pid, signal.SIGKILL)
                    proc.wait()

    @classmethod
    def start_tests(cls, project, workspace, modules=None, tags=None):
        options = f'--test-enable --stop-after-init {f"--test-tags={tags}" if tags else ""}'
        cls.start(
            project=project,
            workspace=workspace,
            modules=modules,
            options=options,
            pty=True,
            demo=True,
        )

    @classmethod
    def l10n_tests(cls, bin_path, db_name, venv_path):
        context = invoke.Context()
        with context.cd(bin_path):
            venv_script_path = Path(venv_path) / 'bin' / 'activate'
            command = f'source {venv_script_path} && {bin_path}/odoo/tests/test_module_operations.py -d {db_name} --standalone all_l10n'
            print(command)
            context.run(command, pty=True)
