#  Copyright 2008-2015 Nokia Networks
#  Copyright 2016-     Robot Framework Foundation
#
#  Licensed under the Apache License, Version 2.0 (the "License");
#  you may not use this file except in compliance with the License.
#  You may obtain a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
#  Unless required by applicable law or agreed to in writing, software
#  distributed under the License is distributed on an "AS IS" BASIS,
#  WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
#  See the License for the specific language governing permissions and
#  limitations under the License.

import sys
from collections.abc import Mapping, Sequence, Set
from datetime import date, datetime, timedelta
from decimal import Decimal
from enum import Enum
from pathlib import Path
from typing import Any, ForwardRef, get_args, get_origin, get_type_hints, Literal, Union

# Standard get_args and get_origin handle at least Annotated wrong in Python 3.8.
if sys.version_info < (3, 9):
    try:
        from typing_extensions import get_args, get_origin
    except ImportError:
        pass
# typing_extensions.Literal is typing.Literal with Python 3.10.1 and newer.
if sys.version_info < (3, 10, 1):
    try:
        from typing_extensions import Literal as ExtLiteral
    except ImportError:
        ExtLiteral = Literal
else:
    ExtLiteral = Literal
# Starting from Python 3.14 Union is UnionType
if sys.version_info >= (3, 10):
    from types import UnionType
else:
    UnionType = Union
# NotRequired and Required are new in Python 3.11.
if sys.version_info >= (3, 11):
    from typing import NotRequired, Required
else:
    try:
        from typing_extensions import NotRequired, Required
    except ImportError:
        NotRequired = Required = object()
# TypeAliasType and `type` syntax are new in Python 3.12.
if sys.version_info >= (3, 12):
    from typing import TypeAliasType

    from .typealiasresolver import RecursiveAlias, resolve_type_alias
else:
    TypeAliasType = type("TypeAliasType", (), {})
    RecursiveAlias = type("RecursiveAlias", (), {})
    resolve_type_alias = lambda alias: alias


from robot.conf import Languages, LanguagesLike
from robot.errors import DataError
from robot.utils import (
    NOT_SET, plural_or_not as s, Secret, setter, SetterAwareType, type_name, type_repr,
    typeddict_types
)
from robot.variables import search_variable, VariableMatch

from ..context import EXECUTION_CONTEXTS
from .customconverters import CustomArgumentConverters
from .typeconverters import TypeConverter

TYPE_NAMES = {
    "...": Ellipsis,
    "ellipsis": Ellipsis,
    "any": Any,
    "object": object,
    "str": str,
    "string": str,
    "unicode": str,
    "bool": bool,
    "boolean": bool,
    "int": int,
    "integer": int,
    "long": int,
    "float": float,
    "double": float,
    "decimal": Decimal,
    "bytes": bytes,
    "bytearray": bytearray,
    "datetime": datetime,
    "date": date,
    "timedelta": timedelta,
    "path": Path,
    "none": type(None),
    "sequence": Sequence,
    "list": list,
    "tuple": tuple,
    "set": set,
    "frozenset": frozenset,
    "mapping": Mapping,
    "map": Mapping,
    "dictionary": dict,
    "dict": dict,
    "union": Union,
    "literal": Literal,
    "secret": Secret,
}
LITERAL_TYPES = (int, str, bytes, bool, Enum, type(None))


class TypeInfo(metaclass=SetterAwareType):
    """Represents an argument type.

    Normally created using the [from_type_hint][robot.running.arguments.typeinfo.TypeInfo.from_type_hint] classmethod.
    With unions and parametrized types, [nested][robot.running.arguments.typeinfo.TypeInfo.nested] contains nested types.

    Values can be converted according to this type info by using the
    [convert][robot.running.arguments.typeinfo.TypeInfo.convert] method.

    Part of the public API starting from Robot Framework 7.0. In such usage
    should be imported via the [robot.api][] package.
    """

    is_typed_dict = False
    __slots__ = ("name", "type", "alias")

    def __init__(
        self,
        name: "str | None" = None,
        type: Any = NOT_SET,
        nested: "Sequence[TypeInfo] | None" = None,
        alias: "str | None" = None,
    ):
        if type is NOT_SET:
            type = TYPE_NAMES.get(name.lower()) if name else None
        self.name = name
        self.type = type
        self.nested = nested
        self.alias = alias

    @setter
    def nested(
        self, nested: "Sequence[TypeInfo] | None"
    ) -> "tuple[TypeInfo, ...] | None":
        """Nested types as a tuple of `TypeInfo` objects.

        Used with parameterized types and unions.
        """
        typ = self.type
        if self.is_union:
            return tuple(nested or ())
        if nested is None:
            return None
        if typ is None:
            return tuple(nested)
        if typ is Literal:
            return self._validate_literal(nested)
        if isinstance(typ, type):
            if issubclass(typ, tuple):
                if nested[-1].type is Ellipsis:
                    return self._validate_nested_count(
                        nested, 2, "Homogenous tuple", offset=-1
                    )
                return tuple(nested)
            if (
                issubclass(typ, Sequence)
                and not issubclass(typ, (str, bytes, bytearray, memoryview))
            ):  # fmt: skip
                return self._validate_nested_count(nested, 1)
            if issubclass(typ, Set):
                return self._validate_nested_count(nested, 1)
            if issubclass(typ, Mapping):
                return self._validate_nested_count(nested, 2)
        if typ in TYPE_NAMES.values():
            self._report_nested_error(nested)
        return tuple(nested)

    def _validate_literal(self, nested):
        if not nested:
            raise DataError("Literal cannot be empty.")
        for info in nested:
            if not isinstance(info.type, LITERAL_TYPES):
                raise DataError(
                    f"Literal supports only integers, strings, bytes, Booleans, enums "
                    f"and None, value {info.name} is {type_name(info.type)}."
                )
        return tuple(nested)

    def _validate_nested_count(self, nested, expected, kind=None, offset=0):
        if len(nested) != expected:
            self._report_nested_error(nested, expected, kind, offset)
        return tuple(nested)

    def _report_nested_error(self, nested, expected=0, kind=None, offset=0):
        expected += offset
        actual = len(nested) + offset
        args = ", ".join(str(n) for n in nested)
        kind = kind or f"'{self.name}{'[]' if expected > 0 else ''}'"
        if expected == 0:
            raise DataError(
                f"{kind} does not accept parameters, "
                f"'{self.name}[{args}]' has {actual}."
            )
        raise DataError(
            f"{kind} requires exactly {expected} parameter{s(expected)}, "
            f"'{self.name}[{args}]' has {actual}."
        )

    @property
    def is_union(self) -> bool:
        return bool(self.name and self.name.title() == "Union")

    @property
    def is_recursive(self) -> bool:
        return self.type is RecursiveAlias

    @classmethod
    def from_type_hint(cls, hint: Any, sequence_is_union: bool = False) -> "TypeInfo":
        """Construct a `TypeInfo` based on a type hint.

        The type hint can be in various different formats:

        - an actual type such as `int`
        - a parameterized type such as `list[int]`
        - a union such as `int | float`
        - a string such as `'int'`, `'list[int]'` or `'int | float'`
        - a `TypedDict` (represented as a [TypedDictInfo][robot.running.arguments.typeinfo.TypedDictInfo])
        - if `sequence_is_union` is `True`, a sequence of type hints like
          `[int, float]` or `('int', 'list[int]')` creates a union

        In special cases using a more specialized method like [from_type][robot.running.arguments.typeinfo.TypeInfo.from_type]
        may be more appropriate than using this generic method.

        Prior to Robot Framework 7.4, sequences always created a union. If you
        need to handle sequences as unions, it is recommended to call
        [from_sequence][robot.running.arguments.typeinfo.TypeInfo.from_sequence] explicitly.
        """
        alias = None
        if hint is NOT_SET:
            return cls()
        if isinstance(hint, cls):
            return hint
        if isinstance(hint, TypeAliasType):
            alias = hint.__name__
            hint = cls._resolve_type_alias(hint)
        if isinstance(hint, ForwardRef):
            hint = hint.__forward_arg__
        if isinstance(hint, typeddict_types):
            return TypedDictInfo(hint.__name__, hint, alias=alias)
        origin = get_origin(hint)
        if origin:
            args = get_args(hint)
            if isinstance(origin, TypeAliasType):
                info = cls.from_type_hint(
                    cls._resolve_type_alias(hint), sequence_is_union
                )
                info.alias = f"{hint.__name__}[{', '.join(type_repr(a) for a in args)}]"
                return info
            if origin is UnionType or origin is Union:
                origin = NOT_SET
                nested = cls._validate_union_params(
                    [cls.from_type_hint(a) for a in args]
                )
            elif origin is Literal or origin is ExtLiteral:
                origin = Literal
                nested = [
                    cls(a.name if isinstance(a, Enum) else repr(a), a) for a in args
                ]
            elif args:
                nested = [cls.from_type_hint(a) for a in args]
            else:
                nested = None
            return cls(type_repr(hint, nested=False), origin, nested, alias=alias)
        if isinstance(hint, str):
            return cls.from_string(hint)
        if isinstance(hint, RecursiveAlias):
            return cls(hint.name, RecursiveAlias, nested=[hint.value])
        if isinstance(hint, Sequence):
            if sequence_is_union:
                return cls.from_sequence(cls._validate_union_params(hint))
            if isinstance(hint, list):
                # Better string representation with Callable params and other lists.
                items = [t.__name__ if isinstance(t, type) else repr(t) for t in hint]
                return cls(f"[{', '.join(items)}]")
        if hint is Any:
            name = "Any"
        elif hint is None:
            name = "None"
            hint = type(None)
        elif hint is Ellipsis:
            name = "..."
        elif hint is Union:
            raise DataError("Union cannot be empty.")
        elif isinstance(hint, type):
            name = type_repr(hint)
        else:
            name = str(hint)
            hint = NOT_SET
        return cls(name, hint, alias=alias)

    @classmethod
    def _resolve_type_alias(cls, alias):
        try:
            return resolve_type_alias(alias)
        except ValueError as err:
            raise DataError(str(err))

    @classmethod
    def _validate_union_params(cls, nested):
        if not nested:
            raise DataError("Union cannot be empty.")
        return tuple(nested)

    @classmethod
    def from_type(cls, hint: type) -> "TypeInfo":
        """Construct a `TypeInfo` based on an actual type.

        Use [from_type_hint][robot.running.arguments.typeinfo.TypeInfo.from_type_hint] if the type hint can also be something else
        than a concrete type such as a string or a type expression.
        """
        return cls(type_repr(hint), hint)

    @classmethod
    def from_string(cls, hint: str) -> "TypeInfo":
        """Construct a `TypeInfo` based on a string.

        In addition to just type names or their aliases like `int` or `integer`,
        supports also parameterized types like `list[int]` as well as unions like
        `int | float`.

        Use [from_type_hint][robot.running.arguments.typeinfo.TypeInfo.from_type_hint] if the type hint can also be something else
        than a string such as an actual type.
        """
        # Needs to be imported here due to cyclic dependency.
        from .typeinfoparser import TypeInfoParser

        try:
            return TypeInfoParser(hint).parse()
        except ValueError as err:
            raise DataError(str(err))

    @classmethod
    def from_sequence(cls, sequence: Sequence) -> "TypeInfo":
        """Construct a `TypeInfo` based on a sequence of types.

        Types can be actual types, strings, or anything else accepted by
        [from_type_hint][robot.running.arguments.typeinfo.TypeInfo.from_type_hint]. If the sequence contains just one type,
        a `TypeInfo` created based on it is returned. If there are more
        types, the returned `TypeInfo` represents a union. Using an empty
        sequence is an error.

        Use [from_type_hint][robot.running.arguments.typeinfo.TypeInfo.from_type_hint] if other types than sequences need to
        be supported.
        """
        infos = []
        for typ in sequence:
            info = cls.from_type_hint(typ, sequence_is_union=True)
            if info.is_union:
                infos.extend(info.nested)
            else:
                infos.append(info)
        if len(infos) == 1:
            return infos[0]
        return cls("Union", nested=infos)

    @classmethod
    def from_variable(
        cls,
        variable: "str | VariableMatch",
        handle_list_and_dict: bool = True,
    ) -> "TypeInfo":
        """Construct a `TypeInfo` based on a variable.

        Type can be specified using syntax like `${x: int}`.

        Args:
            variable: Variable as a string or as an already parsed
                `VariableMatch` object.
            handle_list_and_dict: When `True`, types in list and dictionary
                variables get `list[]` and `dict[]` decoration implicitly.
                For example, `@{x: int}`, `&{x: int}` and `&{x: str=int}`
                yield types `list[int]`, `dict[Any, int]` and `dict[str, int]`,
                respectively.

        Raises:
            DataError: if variable has an unrecognized type. Variable
                not having a type is not an error.

        New in Robot Framework 7.3.
        """
        if isinstance(variable, str):
            variable = search_variable(variable, parse_type=True)
        if not variable.type:
            return cls()
        type_ = variable.type
        if handle_list_and_dict:
            if variable.identifier == "@":
                type_ = f"list[{type_}]"
            elif variable.identifier == "&":
                if "=" in type_:
                    kt, vt = type_.split("=", 1)
                else:
                    kt, vt = "Any", type_
                type_ = f"dict[{kt}, {vt}]"
        info = cls.from_string(type_)
        cls._validate_var_type(info)
        return info

    @classmethod
    def _validate_var_type(cls, info):
        if info.type is None:
            raise DataError(f"Unrecognized type '{info.name}'.")
        if info.nested and info.type is not Literal:
            for nested in info.nested:
                cls._validate_var_type(nested)

    def convert(
        self,
        value: Any,
        name: "str | None" = None,
        custom_converters: "CustomArgumentConverters | dict | None" = None,
        languages: "LanguagesLike" = None,
        kind: str = "Argument",
        allow_unknown: bool = False,
    ) -> object:
        """Convert `value` based on type information this `TypeInfo` contains.

        Args:
            value: Value to convert.
            name: Name of the argument or other thing to convert.
                Used only for error reporting.
            custom_converters: Custom argument converters.
            languages: Language configuration. During execution, uses the
                current language configuration by default.
            kind: Type of the thing to be converted.
                Used only for error reporting.
            allow_unknown: If `False`, a `TypeError` is raised if there
                is no converter for this type or to its nested types. If `True`,
                conversion returns the original value instead.

        Raises:
            ValueError: if conversion fails and `TypeError` if there is
                no converter for this type and unknown converters are not accepted.

        Returns:
            Converted value.
        """
        converter = self.get_converter(custom_converters, languages, allow_unknown)
        return converter.convert(value, name, kind)

    def get_converter(
        self,
        custom_converters: "CustomArgumentConverters | dict | None" = None,
        languages: "LanguagesLike" = None,
        allow_unknown: bool = False,
    ) -> TypeConverter:
        """Get argument converter for this `TypeInfo`.

        Args:
            custom_converters: Custom argument converters.
            languages: Language configuration. During execution, uses the
                current language configuration by default.
            allow_unknown: If `False`, a `TypeError` is raised if there
                is no converter for this type or to its nested types. If `True`,
                a special `UnknownConverter` is returned instead.

        Raises:
            TypeError: if there is no converter and unknown converters
                are not accepted.

        Returns:
            `TypeConverter`.

        The [convert][robot.running.arguments.typeinfo.TypeInfo.convert] method handles the common conversion case, but this
        method can be used if the converter is needed multiple times or it's
        needed also for other purposes than conversion.

        New in Robot Framework 7.2.
        """
        if isinstance(custom_converters, dict):
            custom_converters = CustomArgumentConverters.from_dict(custom_converters)
        if not languages and EXECUTION_CONTEXTS.current:
            languages = EXECUTION_CONTEXTS.current.languages
        elif not isinstance(languages, Languages):
            languages = Languages(languages)
        converter = TypeConverter.converter_for(self, custom_converters, languages)
        if not allow_unknown:
            converter.validate()
        return converter

    def __str__(self):
        if self.alias:
            return self.alias
        if self.is_union:
            return " | ".join(str(n) for n in self.nested)
        name = self.name or ""
        if self.nested is None or self.type is RecursiveAlias:
            return name
        nested = ", ".join(str(n) for n in self.nested)
        return f"{name}[{nested}]"

    def __bool__(self):
        return self.name is not None


class TypedDictInfo(TypeInfo):
    """Represents `TypedDict` used as an argument."""

    is_typed_dict = True
    __slots__ = ("annotations", "required")

    def __init__(self, name: str, type: Any, alias: "str | None" = None):
        super().__init__(name, type, alias=alias)
        type_hints = self._get_type_hints(type)
        # __required_keys__ is new in Python 3.9.
        self.required = getattr(type, "__required_keys__", frozenset())
        if sys.version_info < (3, 11):
            self._handle_typing_extensions_required_and_not_required(type_hints)
        self.annotations = {
            name: TypeInfo.from_type_hint(hint) for name, hint in type_hints.items()
        }

    def _get_type_hints(self, type) -> "dict[str, Any]":
        try:
            return get_type_hints(type)
        except Exception:
            return type.__annotations__

    def _handle_typing_extensions_required_and_not_required(self, type_hints):
        # NotRequired and Required are handled automatically by Python 3.11 and newer,
        # but with older they appear in type hints and need to be handled separately.
        required = set(self.required)
        for key, hint in type_hints.items():
            origin = get_origin(hint)
            if origin is Required:
                required.add(key)
                type_hints[key] = get_args(hint)[0]
            elif origin is NotRequired:
                required.discard(key)
                type_hints[key] = get_args(hint)[0]
        self.required = frozenset(required)
