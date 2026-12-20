#
# Copyright (C) 2009-2020 the sqlparse authors and contributors
# <see AUTHORS file>
#
# This module is part of python-sqlparse and is released under
# the BSD License: https://opensource.org/licenses/BSD-3-Clause

"""filter"""
from __future__ import annotations

from collections.abc import Generator
from typing import Any, IO, TYPE_CHECKING

from sqlparse import lexer
from sqlparse.engine import grouping
from sqlparse.engine.statement_splitter import StatementSplitter
from sqlparse.exceptions import SQLParseError
from sqlparse.filters import StripTrailingSemicolonFilter

if TYPE_CHECKING:
    from sqlparse.sql import Statement


class FilterStack:
    def __init__(self, strip_semicolon: bool = False) -> None:
        self.preprocess: list[Any] = []
        self.stmtprocess: list[Any] = []
        self.postprocess: list[Any] = []
        self._grouping = False
        if strip_semicolon:
            self.stmtprocess.append(StripTrailingSemicolonFilter())

    def enable_grouping(self) -> None:
        self._grouping = True

    def run(
        self, sql: str | bytes | IO[str], encoding: str | None = None
    ) -> Generator[Statement, None, None]:
        try:
            stream = lexer.tokenize(sql, encoding)
            # Process token stream
            for filter_ in self.preprocess:
                stream = filter_.process(stream)

            stream = StatementSplitter().process(stream)

            # Output: Stream processed Statements
            for stmt in stream:
                if self._grouping:
                    stmt = grouping.group(stmt)

                for filter_ in self.stmtprocess:
                    filter_.process(stmt)

                for filter_ in self.postprocess:
                    stmt = filter_.process(stmt)

                yield stmt
        except RecursionError as err:
            raise SQLParseError('Maximum recursion depth exceeded') from err
