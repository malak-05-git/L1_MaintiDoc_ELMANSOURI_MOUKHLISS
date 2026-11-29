"""
Package mcp_server pour MAINTiDOC.
Fournit le serveur d'outils normalisé Model Context Protocol (MCP) et la base GMAO.
"""

from mcp_server.mcp_tools import get_mcp_provider, MCPToolProvider
from mcp_server.gmao_db import get_gmao_db, GMAODatabase

__all__ = ["get_mcp_provider", "MCPToolProvider", "get_gmao_db", "GMAODatabase"]
