"""What the Google Sheets scripts share: the command line and the spreadsheet argument."""
import argparse
import re

_URL_ID = re.compile(r'^https?://docs\.google\.com/spreadsheets/(?:u/\d+/)?d/([A-Za-z0-9_-]+)')
_ID = re.compile(r'^[A-Za-z0-9_-]+$')


def spreadsheet_id(value):
    """Return the spreadsheet ID from an ID or from the full URL copied from the browser."""
    value = value.strip()
    match = _URL_ID.match(value)
    if match:
        return match.group(1)
    if _ID.match(value):
        return value
    raise argparse.ArgumentTypeError('{0!r} is not a spreadsheet ID or a Google Sheets URL'.format(value))


def make_parser(description, range_name=None, range_names=None, sheet_id=False):
    """Build the parser of a script.

    The spreadsheet is always the first argument. `range_name` adds one range, `range_names` adds two or more, each
    with the given default, and `sheet_id` adds the `sheetId` of the sheet to format (0 by default).
    """
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument('spreadsheet', type=spreadsheet_id, help='spreadsheet ID, or the full URL from the browser')
    if range_name is not None:
        parser.add_argument('range', nargs='?', default=range_name, help='range in A1 notation (default: %(default)s)')
    if range_names is not None:
        parser.add_argument('ranges', nargs='*', default=list(range_names),
                            help='ranges in A1 notation (default: %s)' % ' '.join(range_names))
    if sheet_id:
        parser.add_argument('sheet_id', nargs='?', type=int, default=0,
                            help='sheetId of the sheet to format (default: %(default)s)')
    return parser


def parse_args(description, argv=None, **kwargs):
    """Parse the command line. A missing spreadsheet exits with 2, before any sign-in."""
    args = make_parser(description, **kwargs).parse_args(argv)
    if 'ranges' in args and not args.ranges:
        args.ranges = list(kwargs['range_names'])
    return args
