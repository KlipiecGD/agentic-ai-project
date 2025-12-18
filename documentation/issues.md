# Issues 

## `MALFORMED FUNCTION CALL` while using orchestrator agent

### Issue Description

When using the orchestrator agent (`app/app_orchestrator.py`) with MCP tools you may encounter repeated `MALFORMED FUNCTION CALL` error. This error indicates that the agent is not formatting its function calls correctly, leading to failures when attempting to invoke tools like the Financial Data MCP tool and others.

It occurs because the agent tries to print response of a function instead of returning it properly. It is quite common problem using agents with models like Gemini 2.5 flash. I tried several approaches to mitigate it:
- **Adding more specific system instructions** - I tried many different prompts to guide the agent to return proper function call. Giving examples, restricting its responsibilities and providing clear expectations. None of them worked reliably.
- **Adding additional executor agent that holds all the research tools** - idea was to decrease number of tools the main orchestrator has to choose from. However, this approach also failed to resolve the issue.

None of them worked reliably. The only solution that worked consistently was to switch to Gemini 2.5 Pro model. Then the issue disappeared completely.

In case of approach with single main agent (`app/app_single.py`) the issue does not occur even with Gemini 2.5 Flash.

### What to do if you face this issue

1. Switch to Gemini 2.5 Pro or newer model if possible.
2. If you have to use Gemini 2.5 Flash model, consider using the single main agent architecture (`app/app_single.py`) instead of the orchestrator pattern.
3. Try the prompt again - sometimes the error may be temporary - if it doesn't help, try to rephrase your query.

### Additional Resources

If you want to read more about `MALFORMED FUNCTION CALL` errors and how to mitigate them I recommend reading [this article](https://medium.com/@mukrimenurgumus/malformed-function-call-errors-in-multi-agentic-systems-d7462a33b91b). There are also many open issues on GitHub and other forums discussing this problem in context of Google models - [example issue](https://github.com/google/adk-python/issues/1192).
