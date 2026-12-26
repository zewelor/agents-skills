# Refactoring techniques

## 1. Structure & Decomposition

- [`struct-extract-method`](struct-extract-method.md) - Extract Long Methods into Focused Units
- [`struct-extract-class`](struct-extract-class.md) - Extract Class for Single Responsibility
- [`struct-parameter-object`](struct-parameter-object.md) - Introduce Parameter Object for Long Signatures
- [`struct-compose-method`](struct-compose-method.md) - Compose Methods at Single Abstraction Level
- [`struct-replace-method-with-object`](struct-replace-method-with-object.md) - Replace Complex Method with Method Object
- [`struct-single-responsibility`](struct-single-responsibility.md) - One Reason to Change per Class
- [`struct-flatten-deep-nesting`](struct-flatten-deep-nesting.md) - Flatten Deep Nesting with Early Extraction

## 2. Conditional Simplification

- [`cond-guard-clauses`](cond-guard-clauses.md) - Replace Nested Conditionals with Guard Clauses
- [`cond-decompose-conditional`](cond-decompose-conditional.md) - Extract Complex Booleans into Named Predicates
- [`cond-replace-with-polymorphism`](cond-replace-with-polymorphism.md) - Consider Polymorphism for Existing Variants
- [`cond-null-object`](cond-null-object.md) - Replace nil Checks with Null Object
- [`cond-pattern-matching`](cond-pattern-matching.md) - Use Pattern Matching for Structural Conditions
- [`cond-consolidate-duplicates`](cond-consolidate-duplicates.md) - Consolidate Duplicate Conditional Fragments

## 3. Coupling & Dependencies

- [`couple-law-of-demeter`](couple-law-of-demeter.md) - Enforce Law of Demeter with Delegation
- [`couple-feature-envy`](couple-feature-envy.md) - Move Method to Resolve Feature Envy
- [`couple-dependency-injection`](couple-dependency-injection.md) - Inject Dependencies via Constructor Defaults
- [`couple-composition-over-inheritance`](couple-composition-over-inheritance.md) - Replace Mixin with Composed Object
- [`couple-tell-dont-ask`](couple-tell-dont-ask.md) - Tell Objects What to Do, Don't Query Their State
- [`couple-avoid-class-methods-domain`](couple-avoid-class-methods-domain.md) - Avoid Class Methods in Domain Logic

## 4. Ruby Idioms

- [`idiom-prefer-enumerable`](idiom-prefer-enumerable.md) - Use map/select/reject Over each with Accumulator
- [`idiom-keyword-arguments`](idiom-keyword-arguments.md) - Use Keyword Arguments for Clarity
- [`idiom-duck-typing`](idiom-duck-typing.md) - Use respond_to? Over is_a? for Type Checking
- [`idiom-predicate-methods`](idiom-predicate-methods.md) - Name Boolean Methods with ? Suffix
- [`idiom-respond-to-missing`](idiom-respond-to-missing.md) - Always Pair method_missing with respond_to_missing?
- [`idiom-block-yield`](idiom-block-yield.md) - Use yield Over block.call for Simple Blocks
- [`idiom-implicit-return`](idiom-implicit-return.md) - Omit Explicit return for Last Expression

## 5. Data & Value Objects

- [`data-value-object`](data-value-object.md) - Replace Primitive Obsession with Value Objects
- [`data-define-immutable`](data-define-immutable.md) - Use Data.define for Immutable Value Objects
- [`data-encapsulate-collection`](data-encapsulate-collection.md) - Encapsulate Collections Behind Domain Methods
- [`data-replace-data-clump`](data-replace-data-clump.md) - Replace Data Clumps with Grouped Objects
- [`data-separate-query-command`](data-separate-query-command.md) - Separate Query Methods from Command Methods

## 6. Design Patterns

- [`pattern-strategy`](pattern-strategy.md) - Extract Algorithm Variations into Strategy Objects
- [`pattern-factory`](pattern-factory.md) - Use Factory Method to Abstract Object Creation
- [`pattern-template-method`](pattern-template-method.md) - Define Algorithm Skeleton with Template Method
- [`pattern-decorator`](pattern-decorator.md) - Wrap Objects with Decorator for Added Behavior
- [`pattern-null-object-protocol`](pattern-null-object-protocol.md) - Implement Null Object with Full Protocol

## 7. Modern Ruby 3.x

- [`modern-pattern-matching`](modern-pattern-matching.md) - Use case/in for Structural Pattern Matching
- [`modern-deconstruct-keys`](modern-deconstruct-keys.md) - Implement deconstruct_keys for Custom Pattern Matching
- [`modern-endless-methods`](modern-endless-methods.md) - Use Endless Method Definition for Simple Methods
- [`modern-hash-pattern-guard`](modern-hash-pattern-guard.md) - Use Pattern Matching with Guard Clauses
- [`modern-rightward-assignment`](modern-rightward-assignment.md) - Use Rightward Assignment for Pipeline Expressions

## 8. Naming & Readability

- [`name-intention-revealing`](name-intention-revealing.md) - Use Intention-Revealing Names
- [`name-consistent-vocabulary`](name-consistent-vocabulary.md) - Use One Word per Concept Across Codebase
- [`name-avoid-abbreviations`](name-avoid-abbreviations.md) - Spell Out Names Except Universal Abbreviations
- [`name-rename-to-remove-comments`](name-rename-to-remove-comments.md) - Rename to Eliminate Need for Comments
