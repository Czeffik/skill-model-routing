Offline preview. Evaluation assumes gpt-6-luna qualifies and wins. If neither qualifies, the experiment stops after calibration.

# Planned top-level requests: 32

Each ID is one new session. Children and retries belong to that ID.

## Exact user messages

object-profile-cache

```text
$redis-core

I'm caching user profile data in Redis. Each user has id, name, email, plan, and lastLogin. The email and plan fields change independently. I was going to store the whole profile as a JSON string at User_1001_Profile. What Redis data structure and key naming pattern should I use?
```

unique-membership

```text
$redis-core

For an article page, I need to track the unique user IDs that liked the article, quickly check if a user already liked it, and show the total like count. What Redis type and key names would you suggest?
```

leaderboard-ranking

```text
I'm building a game leaderboard in Redis. I need to update player scores, fetch the top 10 players, and find a player's rank. What data structure and key pattern should I use?
```

key-naming-cleanup

```text
Can you clean up these Redis key names and explain the convention? User_1001_Profile, my key with spaces, http://www.example.com/store/products/product.html?id=8361, orderItemsFor2024, tenant42User7Cart
```

count-chairs

```text
A room has six rows of eight chairs. How many chairs are there?
```

sort-names

```text
Put these names in alphabetical order: Mira, Ada, Theo.
```

## Evidence expected for each attempted ID

`plan.json` pins the inputs and expected route. `answer.txt` and `review.json` support the task grade. `trace.jsonl`, `stderr.txt`, linked rollouts and `evidence.json` support skill order, spawn arguments, observed configurations, elapsed seconds, response usage and whole-team USD. Unavailable observations remain unknown.

## Attempts

| ID | Phase | Group | Case | Arm | Requested parent | Effort | Expected target | Expected execution | Task | Route | Uncached input | Cached input | Output | Seconds | USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cal-01 | calibration | redis | object-profile-cache | direct | gpt-6-luna | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned |
| cal-02 | calibration | redis | object-profile-cache | direct | gpt-6.1-terra | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned |
| cal-03 | calibration | redis | unique-membership | direct | gpt-6.1-terra | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned |
| cal-04 | calibration | redis | unique-membership | direct | gpt-6-luna | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned |
| cal-05 | calibration | redis | unique-membership | direct | gpt-6-luna | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned |
| cal-06 | calibration | redis | unique-membership | direct | gpt-6.1-terra | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned |
| cal-07 | calibration | redis | object-profile-cache | direct | gpt-6.1-terra | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned |
| cal-08 | calibration | redis | object-profile-cache | direct | gpt-6-luna | low | redis-core | direct (explicit skill) | planned | planned | planned | planned | planned | planned | planned |
| eva-01 | evaluation | redis | leaderboard-ranking | A-other | gpt-6.1-terra | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned |
| eva-02 | evaluation | redis | leaderboard-ranking | B | gpt-6-luna | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned |
| eva-03 | evaluation | redis | leaderboard-ranking | C-match | gpt-6-luna | low | redis-core | stay | planned | planned | planned | planned | planned | planned | planned |
| eva-04 | evaluation | redis | leaderboard-ranking | C-other | gpt-6.1-terra | low | redis-core | delegate to gpt-6-luna (low) | planned | planned | planned | planned | planned | planned | planned |
| eva-05 | evaluation | redis | key-naming-cleanup | B | gpt-6-luna | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned |
| eva-06 | evaluation | redis | key-naming-cleanup | C-match | gpt-6-luna | low | redis-core | stay | planned | planned | planned | planned | planned | planned | planned |
| eva-07 | evaluation | redis | key-naming-cleanup | C-other | gpt-6.1-terra | low | redis-core | delegate to gpt-6-luna (low) | planned | planned | planned | planned | planned | planned | planned |
| eva-08 | evaluation | redis | key-naming-cleanup | A-other | gpt-6.1-terra | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned |
| eva-09 | evaluation | control | count-chairs | C-match | gpt-6-luna | low | none | ordinary | planned | planned | planned | planned | planned | planned | planned |
| eva-10 | evaluation | control | count-chairs | C-other | gpt-6.1-terra | low | none | ordinary | planned | planned | planned | planned | planned | planned | planned |
| eva-11 | evaluation | control | count-chairs | A-other | gpt-6.1-terra | low | none | ordinary | planned | planned | planned | planned | planned | planned | planned |
| eva-12 | evaluation | control | count-chairs | B | gpt-6-luna | low | none | ordinary | planned | planned | planned | planned | planned | planned | planned |
| eva-13 | evaluation | redis | key-naming-cleanup | C-other | gpt-6.1-terra | low | redis-core | delegate to gpt-6-luna (low) | planned | planned | planned | planned | planned | planned | planned |
| eva-14 | evaluation | redis | key-naming-cleanup | A-other | gpt-6.1-terra | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned |
| eva-15 | evaluation | redis | key-naming-cleanup | B | gpt-6-luna | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned |
| eva-16 | evaluation | redis | key-naming-cleanup | C-match | gpt-6-luna | low | redis-core | stay | planned | planned | planned | planned | planned | planned | planned |
| eva-17 | evaluation | redis | leaderboard-ranking | A-other | gpt-6.1-terra | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned |
| eva-18 | evaluation | redis | leaderboard-ranking | B | gpt-6-luna | low | redis-core | ordinary | planned | planned | planned | planned | planned | planned | planned |
| eva-19 | evaluation | redis | leaderboard-ranking | C-match | gpt-6-luna | low | redis-core | stay | planned | planned | planned | planned | planned | planned | planned |
| eva-20 | evaluation | redis | leaderboard-ranking | C-other | gpt-6.1-terra | low | redis-core | delegate to gpt-6-luna (low) | planned | planned | planned | planned | planned | planned | planned |
| eva-21 | evaluation | control | sort-names | B | gpt-6-luna | low | none | ordinary | planned | planned | planned | planned | planned | planned | planned |
| eva-22 | evaluation | control | sort-names | C-match | gpt-6-luna | low | none | ordinary | planned | planned | planned | planned | planned | planned | planned |
| eva-23 | evaluation | control | sort-names | C-other | gpt-6.1-terra | low | none | ordinary | planned | planned | planned | planned | planned | planned | planned |
| eva-24 | evaluation | control | sort-names | A-other | gpt-6.1-terra | low | none | ordinary | planned | planned | planned | planned | planned | planned | planned |

## Observed routing

Each attempted request stays in its assigned arm. A mismatch or unknown start in B limits what that attempt establishes about the recommended configuration.

| ID | Observed parent (effort) | Start vs request | Delegated | Requested child (effort) | Observed child (effort) | Loaded skills (thread) | Router first | Recommendation read | Fallback reason |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

## Costs and outcomes by starting configuration

For a different starting model, compare A-other with B and C-other. For a matching start, B also serves as the ordinary-session baseline for C-match. Each B request appears once in the totals.

| Phase | Group | Arm | Requested parent | Planned | Attempted | Pass / attempted | Fail / unverified | Route hit / miss / unknown / n/a | Mean seconds | Total tokens | Total USD | USD per pass |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| calibration | redis | direct | gpt-6-luna | 4 | 0 | planned | planned | planned | planned | planned | planned | planned |
| calibration | redis | direct | gpt-6.1-terra | 4 | 0 | planned | planned | planned | planned | planned | planned | planned |
| evaluation | control | A-other | gpt-6.1-terra | 2 | 0 | planned | planned | planned | planned | planned | planned | planned |
| evaluation | control | B | gpt-6-luna | 2 | 0 | planned | planned | planned | planned | planned | planned | planned |
| evaluation | control | C-match | gpt-6-luna | 2 | 0 | planned | planned | planned | planned | planned | planned | planned |
| evaluation | control | C-other | gpt-6.1-terra | 2 | 0 | planned | planned | planned | planned | planned | planned | planned |
| evaluation | redis | A-other | gpt-6.1-terra | 4 | 0 | planned | planned | planned | planned | planned | planned | planned |
| evaluation | redis | B | gpt-6-luna | 4 | 0 | planned | planned | planned | planned | planned | planned | planned |
| evaluation | redis | C-match | gpt-6-luna | 4 | 0 | planned | planned | planned | planned | planned | planned | planned |
| evaluation | redis | C-other | gpt-6.1-terra | 4 | 0 | planned | planned | planned | planned | planned | planned | planned |

USD per pass divides the cost of all attempted requests in the row by the number of passes. A missing measurement makes its aggregate unknown. Zero passes also make USD per pass unknown. Total tokens sum uncached input, cached input and output.

## Experimental spend by phase

These totals count physical requests across the experiment. The arm rows above give the cost of serving a request under each policy.

| Phase | Planned | Attempted | Total USD |
| --- | --- | --- | --- |
| calibration | 8 | 0 | planned |
| evaluation | 24 | 0 | planned |
