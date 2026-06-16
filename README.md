# OpenAI Agents BYO Hosted Agent

This repository is a minimal bring-your-own-agent starter for Microsoft Foundry. It hosts a Python agent built with the OpenAI Agents SDK behind the Foundry Responses host, so you can run the same code locally and deploy it to Foundry with `azd`.

## What’s Included

- A single entry point in [main.py](main.py) that wires an OpenAI Agents SDK agent into the Foundry Responses host.
- Container-based hosting configured through [azure.yaml](azure.yaml) and [Dockerfile](Dockerfile).
- Foundry deployment metadata in [agent.yaml](agent.yaml).
- Bicep infrastructure under [infra/](infra/) for the Foundry project, monitoring, and related resources.

## How It Works

The app reads `FOUNDRY_PROJECT_ENDPOINT` and `AZURE_AI_MODEL_DEPLOYMENT_NAME`, then creates an `AsyncAzureOpenAI` client against your Foundry project. Locally it can use `FOUNDRY_API_KEY`; in Foundry it falls back to Azure identity. The agent itself is intentionally small: it accepts a user message, runs it through the OpenAI Agents SDK, and returns the final text response.

## Prerequisites

1. Python 3.12 or later.
2. Azure Developer CLI (`azd`), installed from the [official install guide](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/install-azd).
3. The `microsoft.foundry` azd extension:
   ```powershell
   azd ext install microsoft.foundry
   ```
4. Sign in to Azure:
   ```powershell
   azd auth login
   ```
5. A Microsoft Foundry project and a deployed model.

## Run Locally

From the repository root:

```powershell
azd ai agent run
```

This starts the host on `http://localhost:8088` and wires up the required environment variables for local execution.

To send a test prompt to the locally running agent:

```powershell
azd ai agent invoke --local "Hello"
```

If you want to run the Python app directly, make sure the environment contains at least `FOUNDRY_PROJECT_ENDPOINT` and `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

## Deploy to Microsoft Foundry

This project is set up for hosted deployment with container publishing.

```powershell
azd deploy
```

After deployment, you can send a message to the hosted agent with:

```powershell
azd ai agent invoke "Hello"
```

Useful follow-up commands:

```powershell
azd ai agent doctor
azd ai agent show
azd ai agent monitor
```

## Project Files

- [main.py](main.py) contains the agent logic and response handler.
- [agent.yaml](agent.yaml) defines the hosted agent metadata and required model deployment name.
- [azure.yaml](azure.yaml) configures `azd` for container deployment.
- [infra/main.bicep](infra/main.bicep) provisions the Foundry project and supporting resources.
- [requirements.txt](requirements.txt) lists the Python dependencies.

## Notes

- This repository is meant to be public and reusable as a starter, so avoid checking in secrets or tenant-specific values.
- The default agent persona is intentionally simple. Update the instructions in [main.py](main.py) if you want a different tone or behavior.
- `agent.yaml` names the hosted service `openai-agents-byo`; keep that aligned with `azure.yaml` if you rename the service.

## Troubleshooting

If `azd ai agent doctor` fails, check that your Foundry project endpoint and model deployment name are correct, and verify that Docker can build the image locally. If the agent starts but cannot answer, confirm the selected model exists in Foundry and that the local environment has valid Azure credentials or `FOUNDRY_API_KEY`.
