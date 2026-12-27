# Semantic View

## semantic_view Outputs

Semantic views are presentation localizations over existing semantic card
results. They should not replace canonical `semantic_cards` output.

### summary_view

Required fields:

```text
type       string  Must be "semantic_summary_view"
source     string|null
counts     object
top_level  array
relations  array
```

### tree_view

Required fields:

```text
type    string  Must be "semantic_tree_view"
format  string  Usually "text"
tree    string
```

### card_view

Required fields:

```text
type       string  Must be "semantic_card_view"
card_id    string
kind       string
title      string
depth      integer|null
level      integer|null
location   string|null
parent_id  string|null
children   array
relations  object
summary    string
```
