### 1. Install Qdrant
```markdown
- Requires Docker: [Get Docker](https://www.docker.com/get-started/)
- You can install it both locally to test and on AWS to deploy  
```bash
docker pull qdrant/qdrant
```

### 2. Clean The Text File You Want To Embed
- Put whatever text you want to store into a `.txt` file.
- Use `text_processing.py` and replace the last line with the text file name. 
- View comments at the top of `text_processing.py` for usage.

(For training AWS' vector DB)

### 3. Upload Cleaned Text Document To AWS:
- AWS Console > Storage > qdrant-database-setup > Objects
- [AWS Console](https://lightsail.aws.amazon.com/ls/webapp/us-west-2/buckets/qdrant-database-setup/objects)
- Drag And Drop Files into the Object List
- Run The Command in the Instance SSH ([Instance SSH](https://lightsail.aws.amazon.com/ls/remote/us-west-2/instances/Qdrant_database/terminal?protocol=ssh))
```bash
aws s3api get-object --bucket qdrant-database-setup --key <file_name_in_bucket> <new_local_file_name>
```

(For running the vector DB locally)

### 3. Create the Qdrant container
- Inside AWS or local terminal.
- Change the '**/workspaces**' to whatever directory you want the embeddings to be stored in if you are not working in GitHub Codespaces. Must be all lowercase filepath.
```bash
docker run -p 6333:6333 -p 6334:6334 -v /workspaces/qdrant_storage:/qdrant/storage:z qdrant/qdrant
```

### 3.5 Start Qdrant inside of terminal if running locally
```bash
docker run -p -d 6333:6333 qdrant/qdrant
```

### 4. Embedding The Text
- Insert chunks from `text_processing.py` into the collection with `vector_interface.py` using the following command:
```bash
python vector_interface.py insert textbook_data chapter8
```
Where 'chapter8' will be the name of whatever JSON file you are putting into the vector DB. For more commands, view the comments inside of `vector_interface.py`.
