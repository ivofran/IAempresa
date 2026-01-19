import json

# Read current documents
with open('documents_store.json', 'r', encoding='utf-8') as f:
    docs = json.load(f)

# Remove duplicates, keeping first occurrence
seen = {}
unique_docs = []
for doc in docs:
    title = doc['title']
    if title not in seen:
        seen[title] = True
        unique_docs.append(doc)

# Renumber IDs
for idx, doc in enumerate(unique_docs, 1):
    doc['id'] = idx

# Write back
with open('documents_store.json', 'w', encoding='utf-8') as f:
    json.dump(unique_docs, f, indent=2, ensure_ascii=False)

print('✅ Documents deduplicated')
print(f'Total documents: {len(unique_docs)}')
for doc in unique_docs:
    print(f'  - {doc["id"]}: {doc["title"]}')
