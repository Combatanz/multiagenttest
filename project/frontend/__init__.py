# -*- coding: utf-8 -*-
"""
前端模块
"""
from .html_content import get_cached_html, get_html_content
from .gradio_ui import UI_CSS, create_gradio_ui

__all__ = ["get_html_content", "get_cached_html", "create_gradio_ui", "UI_CSS"]
