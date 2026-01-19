import json
import os

# Read current documents
with open('documents_store.json', 'r', encoding='utf-8') as f:
    docs = json.load(f)

# Update file paths
base_path = r'c:\Users\Implementador\IA google\backend\uploads'
for doc in docs:
    filename = doc['file_path'].split('/')[-1].split('\\')[-1]
    doc['file_path'] = os.path.join(base_path, filename)

# Write back
with open('documents_store.json', 'w', encoding='utf-8') as f:
    json.dump(docs, f, indent=2, ensure_ascii=False)

print('✅ Documents store updated with correct file paths')
print(f'Total documents: {len(docs)}')
for doc in docs:
    print(f'  - {doc["title"]}: {doc["file_path"]}')
