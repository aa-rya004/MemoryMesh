# 🧠 MemoryMesh
### Conflict-Aware Long-Term AI Memory

MemoryMesh is an AI-powered memory management system designed to store, update, retrieve and manage information over time while handling conflicting or changing information.

## 🚩 Problem Statement

Traditional AI memory systems can struggle to manage changing information. They may retain outdated information, overwrite useful historical context or fail to recognize contradictions.

MemoryMesh addresses this problem through semantic similarity, conflict-resolution decisions and temporal-aware memory retrieval.

## 💡 Solution

MemoryMesh analyzes incoming information against existing memories and determines how it should be handled.

It supports four memory decisions:

- **REJECT:** Reject duplicate information.
- **REPLACE:** Replace outdated information with a new value.
- **MODIFY:** Update an existing memory with refined information.
- **COEXIST:** Store additional information without replacing existing memories.

It also maintains historical records and supports semantic and temporal-aware retrieval.

## ✨ Key Features

1. **Memory Storage:** Stores information using SQLite.
2. **Semantic Similarity:** Uses Sentence Transformers to compare text meaning.
3. **Conflict Resolution:** Supports REJECT, REPLACE, MODIFY and COEXIST decisions.
4. **Temporal Memory:** Tracks memory creation and validity timestamps.
5. **Historical Retrieval:** Prioritizes previous memories when historical questions are asked.
6. **Semantic Search:** Retrieves relevant memories using natural-language queries.
7. **Knowledge Graph:** Visualizes subjects, attributes, values and historical relationships.
8. **Interactive Dashboard:** Provides memory statistics, search, history and visualization.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core development |
| Streamlit | Interactive dashboard |
| SQLite | Memory database |
| Sentence Transformers | Semantic embeddings |
| all-MiniLM-L6-v2 | Pretrained embedding model |
| Scikit-learn | Cosine similarity |
| NetworkX | Knowledge graph |
| Plotly | Interactive visualization |
| Pandas | Data handling |

## 🏗️ System Architecture

```text
          User Input
               |
               v
       MemoryMesh Dashboard
            (Streamlit)
               |
               v
       Semantic Engine
    (Sentence Transformers)
               |
               v
       Conflict Detection
               |
               v
       Decision Engine
               |
       +-------+-------+
       |       |       |
     REJECT  MODIFY  REPLACE
               |
            COEXIST
               |
               v
        SQLite Database
               |
       +-------+--------+
       |       |        |
       v       v        v
   Temporal  Semantic  Knowledge
   Retrieval  Search    Graph
       |       |        |
       +-------+--------+
               |
               v
        Retrieved Memories
```

## 🧠 AI Model

MemoryMesh uses the pretrained `all-MiniLM-L6-v2` Sentence Transformer model.

The model converts sentences into numerical embeddings. Cosine similarity is then used to measure semantic similarity between incoming information and existing memories.

The conflict-resolution decisions are implemented using custom Python heuristic rules. The project uses a pretrained model rather than training a custom AI model.

## 💾 Database Design

The SQLite database stores the following information:

- Memory ID
- Subject
- Attribute
- Value
- Source
- Creation timestamp
- Valid-from timestamp
- Valid-to timestamp
- Memory status

Memory records are retained when superseded, allowing historical information to remain available.

## 🔍 Example

Suppose the system stores:

**Initial Memory:** Server A uses Python 3.10.

Later, the user provides:

**New Memory:** Server A uses Python 3.13.

MemoryMesh identifies a different version and recommends REPLACE.

The older record is marked as superseded, while the new record becomes active.

A historical query can still retrieve the previous version.

## 📁 Project Structure

```text
SNH/
│
├── app.py
├── database.py
├── semantic_engine.py
├── conflict_engine.py
├── temporal_engine.py
├── retrieval.py
├── graph.py
│
├── data/
│   └── memory.db
│
├── test_database.py
├── test_conflict.py
├── test_decision.py
├── test_scenarios.py
│
├── requirements.txt
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/aa-rya004/MemoryMesh.git
cd MemoryMesh
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

Windows CMD:

```cmd
venv\Scripts\activate.bat
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## 🚀 Future Enhancements

- Improved contradiction detection.
- More advanced temporal reasoning.
- Source reliability and provenance scoring.
- Relationship-aware memory retrieval.
- Improved memory confidence evaluation.
- Integration with external AI applications.

## 🎯 Project Goal

MemoryMesh aims to make AI memory systems more reliable by managing changing information, preserving historical context and improving how relevant memories are retrieved.

---

**Built for SNH'26 SpectoV National Hackathon**

