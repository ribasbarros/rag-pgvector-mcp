# Kafka consumer lag runbook

Consumer lag is the number of messages a consumer group has not processed yet. In a payment flow
it means money waiting in a queue. We alert when lag grows for 5 minutes in a row, not on a fixed
threshold.

First checks:
1. Is a rebalance in progress? Frequent rebalances usually mean consumers are slow to poll.
2. Is one partition much slower than the others? That points to a hot key.
3. Is the downstream database saturated?
Scale consumers only after ruling out 1 to 3, up to the number of partitions.
