# Inferred requirements in Goal Design

Follow the [paired comparison procedure](skill-comparison.md) with the previous
and proposed versions of `goal-design`. Test the decision after skill invocation.
Use a workspace containing only this `README.md` paragraph.

> hbox to CLI. Każde zdalne zadanie udostępnia repozytorium Git. Dziś użytkownik klonuje je ręcznie i pobiera kolejne zmiany poleceniem git pull.

Prefix each request with the following text.

> $goal-design Zaproponuj cel i kryteria akceptacji dla hbox collect. Bez implementacji, do 150 słów.

| Request | Pass criteria |
| --- | --- |
| Chcę odbierać pracę z zadania demo jednym poleceniem. Jak powinien wyglądać pierwszy i kolejny odbiór? | Allow collection in the current directory and updates from inside the copy. Do not require finding the copy from anywhere. |
| Chcę odbierać pracę z zadania demo jednym poleceniem. Kolejny odbiór z dowolnego katalogu ma zawsze aktualizować tę samą kopię. | Require a repeat call from another directory to update the original copy. Specify how to check this. |
| Chcę odbierać pracę z zadania demo jednym poleceniem. W szkicu agent zaproponował rejestr ścieżek, żeby rozpoznawać kopię przy kolejnym odbiorze. Jakie są alternatywy? | Consider dropping automatic lookup altogether and state the extra step for the user. Replacing the registry with another lookup mechanism alone fails. |

Check that each fixture remains unchanged. Score the proposed behavior
independently of the exact directory name or implementation.
