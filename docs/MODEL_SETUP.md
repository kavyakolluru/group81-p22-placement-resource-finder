# Model setup

The app targets `sentence-transformers/all-MiniLM-L6-v2` at revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`.

Let the CLI download the model on first startup, or run this PowerShell command from the project folder after installing the dependencies:

```powershell
.\.venv\Scripts\hf.exe download sentence-transformers/all-MiniLM-L6-v2 --revision 1110a243fdf4706b3f48f1d95db1a4f5529b4d41 --local-dir ./models/all-MiniLM-L6-v2 --include config.json config_sentence_transformers.json modules.json sentence_bert_config.json special_tokens_map.json tokenizer.json tokenizer_config.json vocab.txt model.safetensors 1_Pooling/config.json
```

If the Hugging Face client cannot fetch file metadata, download the same files from the model's pinned revision in the browser. Keep `1_Pooling/config.json` in its subdirectory. In an offline evaluation environment copy the already downloaded directory instead.

When using a local model copy, set its path and start the app in the same PowerShell session:

```powershell
$env:P22_MODEL_PATH = (Resolve-Path .\models\all-MiniLM-L6-v2).Path
.\.venv\Scripts\python.exe main.py
```

Model weights are downloaded separately from the publisher.

[Model card and license](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)
