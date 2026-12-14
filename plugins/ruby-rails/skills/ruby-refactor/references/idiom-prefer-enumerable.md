---
title: Use map/select/reject Over each with Accumulator
tags: idiom, enumerable, functional, map, select
---

## Use map/select/reject Over each with Accumulator

Use `map`, `select`, or `reject` when they express the operation more clearly and preserve its behavior.

**Before (mutable accumulator with each):**

```ruby
class OrderReport
  def line_item_totals(order)
    totals = []
    order.line_items.each do |item|
      totals << item.price * item.quantity  # mutable accumulator hides intent
    end
    totals
  end

  def active_users(users)
    results = []
    users.each do |user|
      results << user if user.active? && user.confirmed?  # manual filtering
    end
    results
  end

  def deactivated_emails(users)
    emails = []
    users.each do |user|
      emails << user.email unless user.active?
    end
    emails
  end
end
```

These alternatives assume one item or user per yield. With `each_with_index`,
`select` and `reject` can pass `[user, index]` to the predicate instead of the user.

For `deactivated_emails`, use `reject` followed by `map` only if checking
every user before reading any email is equivalent. Keep the original loop
when side effects or exception order matter.

**Alternative (declarative Enumerable methods):**

```ruby
class OrderReport
  def line_item_totals(order)
    order.line_items.map { |item| item.price * item.quantity }  # map declares transformation
  end

  def active_users(users)
    users.select { |user| user.active? && user.confirmed? }  # select declares filter criteria
  end

  def deactivated_emails(users)
    users.reject(&:active?).map(&:email)  # reject + map chains read as a pipeline
  end
end
```
