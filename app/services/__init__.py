"""Business logic. No HTTP or auth code in here.

Every function takes user_id explicitly, so any caller (REST routes, the MCP
server) can reuse it after resolving the user its own way.
"""


class NotFound(Exception):
    pass


class Conflict(Exception):
    pass
