# Logs Directory

This directory contains log files from the Budget Context7 Agent.

Logs are automatically created with timestamps in the format:
`budget_context7_YYYYMMDD_HHMMSS.log`

## Log Levels

- **INFO**: Normal operation information
- **WARNING**: Warning messages
- **ERROR**: Error messages with stack traces
- **DEBUG**: Detailed debugging information

## Viewing Logs

```bash
# View latest log
tail -f logs/budget_context7_*.log | tail -1

# View all logs
cat logs/budget_context7_*.log

# Search for errors
grep "ERROR" logs/*.log
```

