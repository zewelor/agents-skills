---
title: Avoid Temporary Array Creation
tags: alloc, arrays, temporary, memory
---

## Avoid Temporary Array Creation

Splat operators (`*args`) and array-wrapping patterns silently allocate intermediate arrays on every call. In hot paths, this creates thousands of throwaway objects that pressure the GC. Pass arguments directly or use `Array()` only when the input type genuinely varies.

**Before (splat creates a temporary array per call):**

```ruby
class NotificationService
  def notify_all(users, message)
    users.each do |user|
      send_notification(*build_params(user, message))  # Allocates throwaway array per user
    end
  end

  private

  def build_params(user, message)
    [user.email, message.subject, message.body]  # Array allocated and immediately unpacked
  end
end
```

**Alternative (pass arguments directly):**

```ruby
class NotificationService
  def notify_all(users, message)
    users.each do |user|
      send_notification(user.email, message.subject, message.body)
    end
  end
end
```

**Check whether the splat copy is temporary:**

**Before (returns a fresh Array):**

```ruby
def process_line_items(order)
  items = *order.line_items  # Splat always allocates a new array, even if input is already an array
  items.each do |item|
    update_inventory(item)
  end
end
```

Keep the copy if callers rely on an independent result. `Array#each` returns its
receiver, so clearing the result of the direct version would also clear
`order.line_items`. Keep the copy for snapshot iteration too.

Iterate directly only if the array stays stable, `each` behaves like
`Array#each`, and the return value is unused. An override can change the order.

**Alternative (iterate directly):**

```ruby
def process_line_items(order)
  order.line_items.each do |item|  # No intermediate allocation
    update_inventory(item)
  end
end
```

Preserve splat normalization when `line_items` can be `nil` or a single
non-enumerable object.
