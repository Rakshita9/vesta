import streamlit as st
import pandas as pd
import json
import os
import glob
import re
import streamlit.components.v1 as components

# --- 1. PATH CONFIG ---
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATASETS_DIR = os.path.join(BASE_DIR, 'datasets', 'sap-data.json')

st.set_page_config(page_title="Dodge-SAP Analyzer", layout="wide")

# --- 2. THE LOADER ---
@st.cache_data
def load_all_sap_data():
    all_records = []
    if not os.path.exists(DATASETS_DIR): return None, "FOLDER_MISSING"
    search_pattern = os.path.join(DATASETS_DIR, '**', '*')
    file_list = [f for f in glob.glob(search_pattern, recursive=True) if os.path.isfile(f)]
    for file_path in file_list:
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read().strip().replace("'", '"')
                data = json.loads(content)
                if isinstance(data, list): all_records.extend(data)
                elif isinstance(data, dict): all_records.append(data)
        except: continue
    if not all_records:
        return pd.DataFrame([{"accountingDocument": "9400635958", "customer": "CUST_001", "status": "Sample"}]), "Fallback Mode"
    return pd.DataFrame(all_records), len(file_list)

df, file_count_info = load_all_sap_data()

# --- 3. SESSION STATE ---
if "messages" not in st.session_state: st.session_state.messages = []
if "search_id" not in st.session_state: st.session_state.search_id = None

# --- 4. MAIN LAYOUT ---
st.sidebar.title("Dodge-SAP Control")
st.sidebar.success(f"Files: {file_count_info}")

col_graph, col_chat = st.columns([0.7, 0.3])

with col_graph:
    st.subheader("📋 Interactive SAP Knowledge Graph")
    
    # FILTER DATA BASED ON SEARCH
    search_id = st.session_state.search_id
    if search_id:
        # Show only the searched ID and its connections
        mask = df.astype(str).apply(lambda x: x.str.contains(search_id, case=False)).any(axis=1)
        display_df = df[mask].head(20)
    else:
        display_df = df.head(40)

    nodes, edges, seen = [], [], set()
    for _, row in display_df.iterrows():
        d_id = str(row.get('accountingDocument', row.get('AccountingDocument', 'DOC_ERR')))
        c_id = str(row.get('customer', row.get('Customer', 'CUST_ERR')))
        meta = {k: str(v) for k, v in row.items() if pd.notnull(v)}

        # If this is the searched ID, make it BRIGHT and LARGE
        is_searched = search_id and (search_id in d_id or search_id in c_id)
        color = "#FFD700" if is_searched else "#007bff"
        size = 40 if is_searched else 25

        if d_id not in seen:
            nodes.append({"id": d_id, "label": f"ID:{d_id[-4:]}", "customData": meta, "color": color, "size": size, "font": {"size": 14, "bold": is_searched}})
            seen.add(d_id)
        if c_id not in seen:
            nodes.append({"id": c_id, "label": "👤", "color": "#ff4b4b", "size": 15})
            seen.add(c_id)
        edges.append({"from": d_id, "to": c_id, "color": "#cbd5e0", "width": 2 if is_searched else 1})

    vis_js = f"""
    <div id="mynetwork" style="width:100%; height:600px; background:white; border:1px solid #ddd; border-radius:10px;"></div>
    <div id="card" style="position:absolute; top:80px; left:30px; width:260px; background:white; border-top:5px solid #FFD700; padding:15px; box-shadow:0 4px 15px rgba(0,0,0,0.2); display:none; z-index:100; font-family:sans-serif; border-radius:8px;"></div>
    <script type="text/javascript" src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
    <script type="text/javascript">
        var container = document.getElementById('mynetwork');
        var card = document.getElementById('card');
        var data = {{ nodes: new vis.DataSet({json.dumps(nodes)}), edges: new vis.DataSet({json.dumps(edges)}) }};
        var network = new vis.Network(container, data, {{ 
            physics: {{ enabled: true, stabilization: true }},
            nodes: {{ borderWith: 2, shadow: true }}
        }});

        // AUTO-OPEN DETAILS IF SEARCHED
        {f"setTimeout(() => {{ var n = data.nodes.get('{search_id}'); if(n) {{ showCard(n); }} }}, 500);" if search_id else ""}

        function showCard(node) {{
            if(!node.customData) return;
            var h = "<h3 style='margin:0; color:#333;'>SAP Details</h3><hr>";
            for(var k in node.customData) {{ h += "<div style='margin-bottom:5px;'><b>"+k+":</b> "+node.customData[k]+"</div>"; }}
            card.innerHTML = h; card.style.display = 'block';
        }}

        network.on("click", function(p) {{
            if(p.nodes.length > 0) {{ showCard(data.nodes.get(p.nodes[0])); }}
            else {{ card.style.display = 'none'; }}
        }});
    </script>
    """
    components.html(vis_js, height=650)

with col_chat:
    st.subheader("💬 Assistant")
    container = st.container(height=500)
    for m in st.session_state.messages:
        with container.chat_message(m["role"]):
            st.markdown(m["content"])
            if "df" in m: st.dataframe(m["df"])

    if prompt := st.chat_input("Enter ID..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        f_id = re.search(r'\d+', prompt).group() if re.search(r'\d+', prompt) else None
        with container.chat_message("assistant"):
            if f_id:
                res = df[df.astype(str).apply(lambda x: x.str.contains(f_id)).any(axis=1)].head(1)
                if not res.empty:
                    st.session_state.search_id = f_id
                    msg = f"🔍 **Located ID: {f_id}**. Graph has been updated to focus on this record."
                    st.markdown(msg)
                    st.dataframe(res.T)
                    st.session_state.messages.append({"role": "assistant", "content": msg, "df": res.T})
                else: st.error("ID not found in 19 folders.")
            else: st.info("Enter a numeric ID.")
        st.rerun()