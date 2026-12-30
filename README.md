# Supertonic + SuperCollider Runtime

This repository is being repurposed as a GitHub Actions runtime workspace for the cinematic Hindi dialogue project.

## What the runtime workflow does

The manually triggered workflow:
- creates an Ubuntu runner with network access;
- installs FFmpeg and SuperCollider;
- checks Python and audio tooling;
- checks out the official Supertonic source and attempts its documented ONNX setup;
- stores diagnostic logs and runtime reports as an Actions artifact.

This workflow does **not** grant network access to the ChatGPT local execution environment. It runs on GitHub-hosted infrastructure. It also does not upload private project media or synthesize the final video until the project assets and a verified Supertonic invocation are added.

## Run

1. Open **Actions**.
2. Select **Prepare Audio Runtime**.
3. Choose **Run workflow**.
4. Download the `audio-runtime-report` artifact after completion.

## Safety

No repository secrets are required. The workflow has read-only repository permissions and does not deploy or publish media.
