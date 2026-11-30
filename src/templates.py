from typing import NamedTuple


main_repos = ('odoo', 'enterprise')


class RepoInfo(NamedTuple):
    remote_name: str
    branch: str


template_repos = {
    'odoo':          RepoInfo(remote_name='origin', branch='master'),
    'enterprise':    RepoInfo(remote_name='origin', branch='master'),
    'documentation': RepoInfo(remote_name='origin', branch='master'),
    'runbot':        RepoInfo(remote_name='origin', branch='18.0'),
    'upgrade':       RepoInfo(remote_name='origin', branch='master'),
    'upgrade-util':  RepoInfo(remote_name='origin', branch='master'),
    'iap-apps':      RepoInfo(remote_name='origin', branch='18.0'),
    'tutorials':     RepoInfo(remote_name='origin', branch='19.0')
}

addons_path = {
    'odoo': ["addons", "odoo/addons"],
    'enterprise': ["."],
    'iap-apps': ["iap_common", "iap_extract", "iap_odoo", "iap_services", "iap_website_scraper"],
}

upgrade_path = {
    'upgrade': ['migrations'],
    'upgrade-util': ['src'],
}

origins = {
    'odoo': {
        'origin': 'git@github.com:odoo/odoo',
        'dev': 'git@github.com:odoo-dev/odoo',
    },
    'enterprise': {
        'origin': 'git@github.com:odoo/enterprise',
        'dev': 'git@github.com:odoo-dev/enterprise',
    },
    'upgrade-util': {
        'origin': 'git@github.com:odoo/upgrade-util',
    },
    'upgrade': {
        'origin': 'git@github.com:odoo/upgrade',
    },
    'iap-apps': {
        'origin': 'git@github.com:odoo/iap-apps',
    },
    'documentation': {
        'origin': 'git@github.com:odoo/documentation',
    },
}

post_hook_template = """
self = locals().get('self', object())
"""

shell_file_name = 'comptash.py'
