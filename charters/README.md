# Delegation charters (Chapters 1 and 19)

Portfolio management is already a delegation: the owners of the money hand its management to a manager, under a written policy statement. When the manager hands part of the work to an AI agent, the same questions return: what the agent may do, what it must never do, who answers for it, and when it must stop and hand the work back to a person.

The book answers them with a charter, written to the open [Delegation Charter specification](https://github.com/almma-ai/delegation-charter) (v0.1.2, CC BY 4.0). A charter is platform-neutral: the same terms can be pasted into the instructions of an assistant built in Claude, ChatGPT, Gemini or Copilot.

| File | What it is |
| --- | --- |
| `price-download.charter.json` | The Chapter 1 example: an agent that downloads prices for the holdings and the benchmark. Owner, escalation recipient and approval authority are roles, to be replaced by real people before the charter is activated. |

## Limits worth knowing

- Writing a charter does not enforce it. In a chat assistant, every never-do item tagged `enforced` here is in practice only an instruction, unless the platform can block the tool outside the model. The specification calls that level Declared; Enforced and Verified need a platform that checks each tool call.
- Student work goes only into AI services the university approves for it.

## Validating a charter

The specification repository holds a JSON Schema (`schema/charter-0.1.2.schema.json`). With Python and the `jsonschema` package:

```
pip install jsonschema
python3 -c "import json,jsonschema; jsonschema.validate(json.load(open('price-download.charter.json')), json.load(open('charter-0.1.2.schema.json')))"
```
