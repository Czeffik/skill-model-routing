# skill-model-routing
Experiments in model selection for agent skills across harnesses, measuring task success, cost, and latency.

## How much model does a skill need?
You open a chat with a powerful model to track down a slow database query. Half an hour later, the same model is helping you name a Redis key. Going the other way has its moments, too. A cheap model that needs three attempts can make a surprisingly expensive bargain.

Could we use evals to recommend a model for each skill, using whatever models the current tool offers? We compare keeping the task in the current session with handing it to a subagent running the recommended model. We check whether the job got done correctly, where it went wrong, how long it took, and what it cost.

The recommendation has to earn its keep. The tokens spent deciding who should do the work count, too.