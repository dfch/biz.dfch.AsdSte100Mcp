# Webhook service

## Description

The webhook service removes expired entries from the queue at intervals of 1 hour. The server reads the configuration file at startup. The configuration file contains the webhook address and the retry limit.

## Procedure

1. Go near the server rack.
2. Make sure that the power cable is connected.
3. Do a test of the webhook with the command that follows.
4. Push the test button on the panel.
5. If the webhook does not send a message in ten seconds or less, erase the queue file.
6. If you erased the queue file, start the service again.

```
sudo systemctl restart webhookd
```
