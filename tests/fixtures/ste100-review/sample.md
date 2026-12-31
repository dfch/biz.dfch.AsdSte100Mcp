# Webhook service

## Description

The webhook service removes old entries from the queue every hour. The configuration file is read by the server at startup; it contains the webhook address and the retry limit.

## Procedure

1. Approach the server rack and make sure that the power cable is connected.
2. Test the webhook with the command below.
3. If the webhook does not send a message within ten seconds after you push the test button on the panel, delete the queue file and start the service again.

```
sudo systemctl restart webhookd
```
