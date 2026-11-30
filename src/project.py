import json
from pathlib import Path

from json_mixin import JsonMixin
from paths import ensure
from repo import Repo
from templates import main_repos, origins, template_repos
from workspace import Workspace


def create_template(name, db_name, shell_file=None):
    return Workspace(
        name=name,
        db_name=db_name,
        repos={
            repo_name: Repo(origins[repo_name][repo_info.remote_name], repo_info.branch)
            for repo_name in main_repos
            if (repo_info := template_repos[repo_name])
        },
        modules=['base'],
        db_dump_file=f'{name}.dmp',
        post_hook_script='post_hook.py',
        venv_path='.venv',
        rc_file='.odoorc',
        shell_file=shell_file,
        extra_config=None,
    ).to_json()


class Project(JsonMixin):

    def __init__(self, name, path, last_used, db_name=None, extra_config=None, shell_file=None):
        self.name = name
        self.path = path
        self.last_used = last_used or 'master'
        self.db_name = db_name or 'odoo'
        self.extra_config = extra_config or {}
        self.shell_file = shell_file

    @classmethod
    def from_json(cls, data):
        return Project(
            data.get('name'),
            str(data.get('path')),
            data.get('last_used'),
            data.get('db_name'),
            data.get('extra_config'),
            data.get('shell_file'),
        )

    def to_json(self):
        data = {
            'name': self.name,
            'path': str(self.path),
            'last_used': self.last_used,
            'db_name': self.db_name,
            'extra_config': self.extra_config,
            'shell_file': self.shell_file,
        }
        return json.dumps(data, indent=4)


class Projects(JsonMixin, dict):

    def __init__(self, projects=None, path=None):
        self.path = Path(path)
        self.update(projects or {})

    @classmethod
    def from_json(cls, data):
        projects = {k: Project.from_json(v) for k, v in data.items() if k != 'path'}
        path = data.get("path")
        return Projects(projects, path)

    def to_json(self):
        data = {k: v.__dict__ for k, v in self.items()}
        data['path'] = str(self.path)
        return json.dumps(data, indent=4)

    @classmethod
    def load(cls, path):
        return Projects.load_json(path) or Projects(path=path)

    def save(self):
        ensure(self.path.parent)
        return self.save_json(self.path)
