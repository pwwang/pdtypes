# pdtypes

Show data types for pandas data frames in terminal and notebooks.

`pdtypes` monkey-patches the pandas formatters, so every place a data frame is
rendered — `repr`, `to_string`, `to_html`, Jupyter — gains a dtype row.

## Installation

```shell
pip install -U pdtypes
```

## Usage

Patching is enabled by default:

```python
import pdtypes
```

To disable patching and get everything back to what it was:

```python
import pdtypes

# ...
pdtypes.unpatch()

# To patch again
pdtypes.patch()
```

## What it changes

| Without pdtypes | With pdtypes |
| --------------- | ------------ |
| ![terminal without pdtypes](terminal_without_pdtypes.png) | ![terminal with pdtypes](terminal_with_pdtypes.png) |
| ![terminal without pdtypes, groupby](terminal_without_pdtypes_gf.png) | ![terminal with pdtypes, groupby](terminal_with_pdtypes_gf.png) |
| ![notebook without pdtypes](notebook_without_pdtypes.png) | ![notebook with pdtypes](notebook_with_pdtypes.png) |
| ![notebook without pdtypes, groupby](notebook_without_pdtypes_gf.png) | ![notebook with pdtypes, groupby](notebook_with_pdtypes_gf.png) |

Data frames nested inside another data frame are collapsed to a `<DF n x m>`
placeholder, and groupby reprs gain a footer naming the groups.
