#
# Copyright (C) 2009-2020 the sqlparse authors and contributors
# <see AUTHORS file>
#
# This module is part of python-sqlparse and is released under
# the BSD License: https://opensource.org/licenses/BSD-3-Clause

from __future__ import annotations

import re
from collections.abc import Iterable, Iterator

from sqlparse import sql
from sqlparse import tokens as T


# FIXME: Doesn't work
class RightMarginFilter:
    keep_together = (
        # sql.TypeCast, sql.Identifier, sql.Alias,
    )

    def __init__(self, width: int = 79) -> None:
        self.width = width
        self.line = ''

    def _process(
        self, group: sql.TokenList, stream: Iterable[sql.TokenList]
    ) -> Iterator[sql.Token]:
        for token in stream:
            if token.is_whitespace and '\n' in token.value:
                if token.value.endswith('\n'):
                    self.line = ''
                else:
                    self.line = token.value.splitlines()[-1]
            elif token.is_group and type(token) not in self.keep_together:
                token.tokens = self._process(token, token.tokens)
            else:
                val = str(token)
                if len(self.line) + len(val) > self.width:
                    match = re.search(r'^ +', self.line)
                    if match is not None:
                        indent = match.group()
                    else:
                        indent = ''
                    yield sql.Token(T.Whitespace, f'\n{indent}')
                    self.line = indent
                self.line += val
            yield token

    def process(self, group: sql.TokenList) -> None:
        # return
        # group.tokens = self._process(group, group.tokens)
        raise NotImplementedError
