import chromadb

# Initialize the database (it saves to a folder called chroma_db inside your data folder)
client = chromadb.PersistentClient(path="./data/chroma_db")
collection = client.get_or_create_collection(name="sigma_rules")

def populate_database():
    """
    Adds our initial library of Sigma rules to the database.
    """
    # Check if we already added them to avoid duplicates
    if collection.count() > 0:
        print("Vector Database is already populated!")
        return

    print(" Populating Vector Database with Sigma Rules...")
    
    # Let's add 3 realistic Sigma rules to our library
    rules = [
        {
            "id": "rule_001",
            "rule": "title: Suspicious PowerShell Execution\nid: a1b2c3d4\nstatus: experimental\nlevel: high\ndescription: Detects suspicious PowerShell execution with obfuscation flags\nlogsource:\n  product: windows\n  category: process_creation\ndetection:\n  selection:\n    Image|endswith: '\\powershell.exe'\n    CommandLine|contains: '-enc'\n  condition: selection",
            "mitre_id": "T1059.001",
            "tactic": "Execution"
        },
        {
            "id": "rule_002",
            "rule": "title: Scheduled Task Creation\nid: b2c3d4e5\nstatus: experimental\nlevel: medium\ndescription: Detects the creation of a scheduled task for persistence\nlogsource:\n  product: windows\n  category: process_creation\ndetection:\n  selection:\n    Image|endswith: '\\schtasks.exe'\n    CommandLine|contains: '/create'\n  condition: selection",
            "mitre_id": "T1053.005",
            "tactic": "Persistence"
        },
        {
            "id": "rule_003",
            "rule": "title: Mimikatz Command Line\nid: c3d4e5f6\nstatus: experimental\nlevel: critical\ndescription: Detects command line arguments used by Mimikatz to dump credentials\nlogsource:\n  product: windows\n  category: process_creation\ndetection:\n  selection:\n    CommandLine|contains: 'sekurlsa::logonpasswords'\n  condition: selection",
            "mitre_id": "T1003.001",
            "tactic": "Credential Access"
        }
    ]

    # Extract the data into lists for ChromaDB
    ids = [r["id"] for r in rules]
    documents = [r["rule"] for r in rules]
    metadatas = [{"mitre_id": r["mitre_id"], "tactic": r["tactic"]} for r in rules]

    # Add them to the database!
    collection.add(
        ids=ids,
        documents=documents,
        metadatas=metadatas
    )
    print(f"✅ Successfully added {len(rules)} rules to the Vector Database!")

def search_sigma_rules(query_text, n_results=2):
    """
    Searches the database for rules that are semantically similar to the query.
    """
    results = collection.query(
        query_texts=[query_text],
        n_results=n_results
    )
    # Return the matching rules and their metadata
    return results['documents'][0], results['metadatas'][0]