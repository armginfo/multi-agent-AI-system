# Ubuntu practice labs

This archive includes the offline exercises, a 16-page study guide and the local intent router. The router next to the archive is an identical copy for readers who already have the exercises. Keep it next to practice.py.

## Download from the Ubuntu terminal

Use a new directory to keep existing labs and results intact. The GitHub download replaces the optional Mac transfer on page 2.

```bash
(
set -e
mkdir -p "$HOME/labs"
work=$(mktemp -d "$HOME/labs/csip-XXXXXX")
cd "$work"
echo "$work"
base=https://raw.githubusercontent.com/armginfo/multi-agent-AI-system/ubuntu-labs/ubuntu-labs
for file in Ubuntu-AI-Labs.zip intent_router.py SHA256SUMS
do
  curl -fsSLO "$base/$file"
done
sha256sum -c SHA256SUMS
python3 -I -B -S -m zipfile -e Ubuntu-AI-Labs.zip .
cd AI-Labs
pwd
python3 -B intent_router.py --self-test
python3 -B practice.py start
)
```

Expect a mock router pass and 5 teams, 25 skills and 23 tools. The checks run without a model. Use the printed AI-Labs path to return to the exercises.

## Optional local inference

From the extracted AI-Labs directory, use `python3 -B practice.py models` to check local Ollama. If the expected Mistral tag is already installed, run `python3 -B intent_router.py`. Use synthetic data only. Keep run outputs private.

These are companion exercises. Installing the full customer service application is a separate task. See SOURCES.md and the included license files for attribution.
