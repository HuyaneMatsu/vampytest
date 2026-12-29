from scarletio import DEFAULT_ANSI_HIGHLIGHTER, get_highlight_streamer, iter_split_ansi_format_codes

from ....assertions import (
    AssertionBase, AssertionContains, AssertionEquals, AssertionIdentical, AssertionInstance, AssertionNotContains,
    AssertionNotEquals, AssertionHas, AssertionNotIdentical, AssertionRaising, AssertionSubtype, AssertionValueEvaluationFalse,
    AssertionValueEvaluationTrue, assert_eq, assert_instance
)
from ....utils import _
from ....wrappers import call_from

from ..assertion_rendering import produce_assertion


def _iter_options():
    # AssertionContains -> default
    assertion = AssertionContains(0, [1])
    
    yield (
        assertion,
        None,
        (
            'operation = value_0 in value_1\n'
            'value_0 = 0\n'
            'value_1 = [1]\n'
        ),
    )
    
    # AssertionContains -> reverse
    assertion = AssertionContains(12, [12], reverse = True)
    
    yield (
        assertion,
        None,
        (
            'operation = value_0 in value_1\n'
            'value_0 = 12\n'
            'value_1 = [12]\n'
            'reverse = True\n'
        ),
    )
    
    # AssertionEquals -> default
    assertion = AssertionEquals(0, 1)
    
    yield (
        assertion,
        None,
        (
            'operation = value_0 == value_1\n'
            'value_0 = 0\n'
            'value_1 = 1\n'
        ),
    )
    
    # AssertionEquals -> dictionaries, with unhashable values and a changed key
    for highlighter in (None, DEFAULT_ANSI_HIGHLIGHTER):
        yield (
            AssertionEquals({10: 'old', 3: [1], 1: None}, {3: [1], 10: 'new', 2: None}),
            highlighter,
            (
                'operation = value_0 == value_1\n'
                "value_0 = {10: 'old', 3: [1], 1: None}\n"
                "value_1 = {3: [1], 10: 'new', 2: None}\n"
                'Common items:\n'
                '{\n'
                '    3: [1],\n'
                '}\n'
                'Different items:\n'
                '{\n'
                '+   1: None,\n'
                '-   2: None,\n'
                "+   10: 'old',\n"
                "-   10: 'new',\n"
                '}\n'
            ),
        )

    # AssertionEquals -> reverse
    assertion = AssertionEquals(12, 12, reverse = True)
    
    yield (
        assertion,
        None,
        (
            'operation = value_0 == value_1\n'
            'value_0 = 12\n'
            'value_1 = 12\n'
            'reverse = True\n'
        ),
    )
    
    # AssertionHas -> highlighted
    assertion = AssertionHas([1], 0)
    
    yield (
        assertion,
        DEFAULT_ANSI_HIGHLIGHTER,
        (
            'operation = value_1 in value_0\n'
            'value_0 = [1]\n'
            'value_1 = 0\n'
        ),
    )
    
    # AssertionHas -> default
    assertion = AssertionHas([1], 0)
    
    yield (
        assertion,
        None,
        (
            'operation = value_1 in value_0\n'
            'value_0 = [1]\n'
            'value_1 = 0\n'
        ),
    )
    
    # AssertionHas -> reverse
    assertion = AssertionHas([12], 12, reverse = True)
    
    yield (
        assertion,
        None,
        (
            'operation = value_1 in value_0\n'
            'value_0 = [12]\n'
            'value_1 = 12\n'
            'reverse = True\n'
        ),
    )
    
    # AssertionHas -> highlighted
    assertion = AssertionHas([1], 0)
    
    yield (
        assertion,
        DEFAULT_ANSI_HIGHLIGHTER,
        (
            'operation = value_1 in value_0\n'
            'value_0 = [1]\n'
            'value_1 = 0\n'
        ),
    )
    
    # AssertionEquals -> highlighted
    assertion = AssertionEquals(0, 1)
    
    yield (
        assertion,
        DEFAULT_ANSI_HIGHLIGHTER,
        (
            'operation = value_0 == value_1\n'
            'value_0 = 0\n'
            'value_1 = 1\n'
        ),
    )
    
    # AssertionValueEvaluationFalse -> default
    assertion = AssertionValueEvaluationFalse(12)
    
    yield (
        assertion,
        None,
        (
            'operation = not bool(value)\n'
            'value = 12\n'
        ),
    )
    
    # AssertionValueEvaluationFalse -> reverse
    assertion = AssertionValueEvaluationFalse(0, reverse = True)
    
    yield (
        assertion,
        None,
        (
            'operation = not bool(value)\n'
            'value = 0\n'
            'reverse = True\n'
        ),
    )
    
    # AssertionValueEvaluationFalse -> highlighted
    assertion = AssertionValueEvaluationFalse(12)
    
    yield (
        assertion,
        DEFAULT_ANSI_HIGHLIGHTER,
        (
            'operation = not bool(value)\n'
            'value = 12\n'
        ),
    )
    
    # AssertionValueEvaluationTrue -> default
    assertion = AssertionValueEvaluationTrue(0)
    
    yield (
        assertion,
        None,
        (
            'operation = bool(value)\n'
            'value = 0\n'
        ),
    )
    
    # AssertionValueEvaluationTrue -> reverse
    assertion = AssertionValueEvaluationTrue(12, reverse = True)
    
    yield (
        assertion,
        None,
        (
            'operation = bool(value)\n'
            'value = 12\n'
            'reverse = True\n'
        ),
    )
    
    # AssertionValueEvaluationTrue -> highlighted
    assertion = AssertionValueEvaluationTrue(0)
    
    yield (
        assertion,
        DEFAULT_ANSI_HIGHLIGHTER,
        (
            'operation = bool(value)\n'
            'value = 0\n'
        ),
    )
    
    # AssertionIdentical -> default
    assertion = AssertionIdentical(1, 2)
    
    yield (
        assertion,
        None,
        (
            'operation = value_0 is value_1\n'
            'value_0 = 1\n'
            'value_1 = 2\n'
        ),
    )
    
    # AssertionIdentical -> reverse
    assertion = AssertionIdentical(None, None, reverse = True)
    
    yield (
        assertion,
        None,
        (
            'operation = value_0 is value_1\n'
            'value_0 = None\n'
            'value_1 = None\n'
            'reverse = True\n'
        ),
    )
    
    # AssertionIdentical -> highlighted
    assertion = AssertionIdentical(1, 2)
    
    yield (
        assertion,
        DEFAULT_ANSI_HIGHLIGHTER,
        (
            'operation = value_0 is value_1\n'
            'value_0 = 1\n'
            'value_1 = 2\n'
        ),
    )
    
    # AssertionNotContains -> default
    assertion = AssertionNotContains(0, [12])
    
    yield (
        assertion,
        None,
        (
            'operation = value_0 not in value_1\n'
            'value_0 = 0\n'
            'value_1 = [12]\n'
        ),
    )
    
    # AssertionNotContains -> reverse
    assertion = AssertionNotContains(12, [1], reverse = True)
    
    yield (
        assertion,
        None,
        (
            'operation = value_0 not in value_1\n'
            'value_0 = 12\n'
            'value_1 = [1]\n'
            'reverse = True\n'
        ),
    )
    
    # AssertionNotContains -> highlighted
    assertion = AssertionNotContains(0, [12])
    
    yield (
        assertion,
        DEFAULT_ANSI_HIGHLIGHTER,
        (
            'operation = value_0 not in value_1\n'
            'value_0 = 0\n'
            'value_1 = [12]\n'
        ),
    )
    
    # AssertionNotEquals -> default
    assertion = AssertionNotEquals(12, 12)
    
    yield (
        assertion,
        None,
        (
            'operation = value_0 != value_1\n'
            'value_0 = 12\n'
            'value_1 = 12\n'
        ),
    )
    
    # AssertionNotEquals -> equal dictionaries with keys that cannot be compared
    yield (
        AssertionNotEquals({2: 0, 'a': 1}, {2: 0, 'a': 1}),
        None,
        (
            'operation = value_0 != value_1\n'
            "value_0 = {2: 0, 'a': 1}\n"
            "value_1 = {2: 0, 'a': 1}\n"
            'Common items:\n'
            '{\n'
            "    'a': 1,\n"
            '    2: 0,\n'
            '}\n'
            'Different items:\n'
            '{\n'
            '}\n'
        ),
    )

    # AssertionNotEquals -> reverse
    assertion = AssertionNotEquals(0, 1, reverse = True)
    
    yield (
        assertion,
        None,
        (
            'operation = value_0 != value_1\n'
            'value_0 = 0\n'
            'value_1 = 1\n'
            'reverse = True\n'
        ),
    )
    
    # AssertionNotEquals -> highlighted
    assertion = AssertionNotEquals(12, 12)
    
    yield (
        assertion,
        DEFAULT_ANSI_HIGHLIGHTER,
        (
            'operation = value_0 != value_1\n'
            'value_0 = 12\n'
            'value_1 = 12\n'
        ),
    )
    
    # AssertionNotContains -> default
    assertion = AssertionNotContains(0, [12])
    
    yield (
        assertion,
        None,
        (
            'operation = value_0 not in value_1\n'
            'value_0 = 0\n'
            'value_1 = [12]\n'
        ),
    )
    
    # AssertionNotContains -> reverse
    assertion = AssertionNotContains(12, [1], reverse = True)
    
    yield (
        assertion,
        None,
        (
            'operation = value_0 not in value_1\n'
            'value_0 = 12\n'
            'value_1 = [1]\n'
            'reverse = True\n'
        ),
    )
    
    # AssertionNotContains -> highlighted
    assertion = AssertionNotContains(0, [12])
    
    yield (
        assertion,
        DEFAULT_ANSI_HIGHLIGHTER,
        (
            'operation = value_0 not in value_1\n'
            'value_0 = 0\n'
            'value_1 = [12]\n'
        ),
    )
    
    # AssertionNotIdentical -> default
    assertion = AssertionNotIdentical(None, None)
    
    yield (
        assertion,
        None,
        (
            'operation = value_0 is not value_1\n'
            'value_0 = None\n'
            'value_1 = None\n'
        ),
    )
    
    # AssertionNotIdentical -> reverse
    assertion = AssertionNotIdentical(1, 2, reverse = True)
    
    yield (
        assertion,
        None,
        (
            'operation = value_0 is not value_1\n'
            'value_0 = 1\n'
            'value_1 = 2\n'
            'reverse = True\n'
        ),
    )
    
    # AssertionNotIdentical -> highlighted
    assertion = AssertionNotIdentical(None, None)
    
    yield (
        assertion,
        DEFAULT_ANSI_HIGHLIGHTER,
        (
            'operation = value_0 is not value_1\n'
            'value_0 = None\n'
            'value_1 = None\n'
        ),
    )
    
    # AssertionRaising -> default
    assertion = AssertionRaising(ValueError)
    
    yield (
        assertion,
        None,
        (
            'operation = try except\n'
            'expected_exceptions = ValueError\n'
        ),
    )
    
    # AssertionRaising -> multiple accepted types & instance
    assertion = AssertionRaising(ValueError, IndexError, KeyError(12))
    
    yield (
        assertion,
        None,
        (
            'operation = try except\n'
            'expected_exceptions = IndexError, KeyError(12), ValueError\n'
        ),
    )
    
    
    # AssertionRaising -> accept_subtypes
    assertion = AssertionRaising(ValueError, accept_subtypes = False)
    
    yield (
        assertion,
        None,
        (
            'operation = try except\n'
            'expected_exceptions = ValueError\n'
            'accept_subtypes = False\n'
        ),
    )
    
    
    # AssertionRaising -> where
    where = lambda exception: not exception.args
    assertion = AssertionRaising(ValueError, where = where)
    
    yield (
        assertion,
        None,
        (
            f'operation = try except\n'
            f'expected_exceptions = ValueError\n'
            f'where = {where!r}\n'
        ),
    )
    
    # AssertionRaising -> highlighted
    assertion = AssertionRaising(ValueError)
    
    yield (
        assertion,
        DEFAULT_ANSI_HIGHLIGHTER,
        (
            'operation = try except\n'
            'expected_exceptions = ValueError\n'
        ),
    )
    
    # AssertionInstance -> default
    assertion = AssertionInstance(0, str)
    
    yield (
        assertion,
        None,
        (
            'operation = isinstance(value, expected_types)\n'
            'value = 0\n'
            'expected_types = str\n'
        ),
    )
    
    # AssertionInstance -> multiple expected types.
    assertion = AssertionInstance(0, str, float)
    
    yield (
        assertion,
        None,
        (
            'operation = isinstance(value, expected_types)\n'
            'value = 0\n'
            'expected_types = float, str\n'
        ),
    )
    
    # AssertionInstance -> reverse
    assertion = AssertionInstance(1, int, reverse = True)
    
    yield (
        assertion,
        None,
        (
            'operation = isinstance(value, expected_types)\n'
            'value = 1\n'
            'expected_types = int\n'
            'reverse = True\n'
        ),
    )
    
    # AssertionInstance -> nullable
    assertion = AssertionInstance(1, str, nullable = True)
    
    yield (
        assertion,
        None,
        (
            'operation = value is None or isinstance(value, expected_types)\n'
            'value = 1\n'
            'expected_types = str\n'
            'nullable = True\n'
        ),
    )
    
    # AssertionInstance -> not accept_subtypes
    assertion = AssertionInstance(True, int, accept_subtypes = False)
    
    yield (
        assertion,
        None,
        (
            'operation = type(value) in expected_types\n'
            'value = True\n'
            'expected_types = int\n'
            'accept_subtypes = False\n'
        ),
    )
    
    # AssertionInstance -> highlighted
    assertion = AssertionInstance(0, str)
    
    yield (
        assertion,
        DEFAULT_ANSI_HIGHLIGHTER,
        (
            'operation = isinstance(value, expected_types)\n'
            'value = 0\n'
            'expected_types = str\n'
        ),
    )
    
    # AssertionSubtype -> default
    assertion = AssertionSubtype(0, str)
    
    yield (
        assertion,
        None,
        (
            'operation = isinstance(value, type) and issubclass(value, expected_types)\n'
            'value = 0\n'
            'expected_types = str\n'
        ),
    )
    
    # AssertionSubtype -> multiple types
    assertion = AssertionSubtype(0, str, float)
    
    yield (
        assertion,
        None,
        (
            'operation = isinstance(value, type) and issubclass(value, expected_types)\n'
            'value = 0\n'
            'expected_types = float, str\n'
        ),
    )
    
    # AssertionSubtype -> reverse
    assertion = AssertionSubtype(1, int, reverse = True)
    
    yield (
        assertion,
        None,
        (
            'operation = isinstance(value, type) and issubclass(value, expected_types)\n'
            'value = 1\n'
            'expected_types = int\n'
            'reverse = True\n'
        ),
    )
    
    # AssertionSubtype -> nullable
    assertion = AssertionSubtype(1, str, nullable = True)
    
    yield (
        assertion,
        None,
        (
            'operation = value is None or isinstance(value, type) and issubclass(value, expected_types)\n'
            'value = 1\n'
            'expected_types = str\n'
            'nullable = True\n'
        ),
    )
    
    # AssertionSubtype -> highlighted
    assertion = AssertionSubtype(0, str)
    
    yield (
        assertion,
        DEFAULT_ANSI_HIGHLIGHTER,
        (
            'operation = isinstance(value, type) and issubclass(value, expected_types)\n'
            'value = 0\n'
            'expected_types = str\n'
        ),
    )
    
    # AssertionBase (unknown) -> default
    assertion = AssertionBase()
    
    yield (
        assertion,
        None,
        (
            f'operation = unknown\n'
            f'type = {AssertionBase.__name__}\n'
        ),
    )
    
    # AssertionBase (unknown) -> highlighted
    assertion = AssertionBase()
    
    yield (
        assertion,
        DEFAULT_ANSI_HIGHLIGHTER,
        (
            f'operation = unknown\n'
            f'type = {AssertionBase.__name__}\n'
        ),
    )


@_(call_from(_iter_options()).returning_last())
def test__produce_assertion(assertion, highlighter):
    """
    Tests whether ``produce_assertion`` works as intended.
    
    Parameters
    ----------
    assertion : ``AssertionBase``
        The assertion to render.
    
    highlighter : ``None | HighlightFormatterContext``
        Highlighter to use.
    
    Returns
    -------
    output : `str`
    """
    highlight_streamer = get_highlight_streamer(highlighter)
    output = []
    
    for item in produce_assertion(assertion):
        output.extend(highlight_streamer.asend(item))
        
    output.extend(highlight_streamer.asend(None))
    
    for element in output:
        assert_instance(element, str)
    
    output_string = ''.join(output)
    split = [*iter_split_ansi_format_codes(output_string)]
    assert_eq(
        any(item[0] for item in split),
        (highlighter is not None),
    )
    
    return ''.join([item[1] for item in split if not item[0]])
