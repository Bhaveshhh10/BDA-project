"""Page 8: System Architecture & Infrastructure — Docker stack, live status, and Web UIs."""

import pandas as pd
import streamlit as st
from components.architecture import render_pipeline_graphviz
from components.ui import info_card, section_header
from config.settings import EVIDENCE_HDFS, EVIDENCE_HIVE, EVIDENCE_MR, WEB_UIS
from data.loader import check_live_docker_containers


def render() -> None:
    section_header(
        "INFRASTRUCTURE",
        "System Architecture & Cluster Status",
        "11-container Docker Compose Big Data stack (Hadoop 3.3.6, YARN, Hive 4.0.0, Pig 0.17.0, PostgreSQL 15, Python 3.11).",
    )

    render_pipeline_graphviz()

    st.markdown("### Container Architecture & Component Roles")
    comp_df = pd.DataFrame([
        {"Service": "bda-namenode", "Image": "apache/hadoop:3.3.6", "Ports": "9870, 9000", "Role": "HDFS NameNode (metadata & block mapping)"},
        {"Service": "bda-datanode1 / 2", "Image": "apache/hadoop:3.3.6", "Ports": "9864, 9865", "Role": "2 HDFS DataNodes (block storage & replication=2)"},
        {"Service": "bda-resourcemanager", "Image": "apache/hadoop:3.3.6", "Ports": "8088", "Role": "YARN ResourceManager (bind-host=0.0.0.0)"},
        {"Service": "bda-nodemanager", "Image": "apache/hadoop:3.3.6", "Ports": "8042", "Role": "YARN NodeManager (3072 MB RAM, 4 vCores)"},
        {"Service": "bda-historyserver", "Image": "apache/hadoop:3.3.6", "Ports": "19888", "Role": "MapReduce JobHistory Server"},
        {"Service": "bda-postgres-metastore", "Image": "postgres:15-alpine", "Ports": "5432", "Role": "Relational DB for Hive Metastore"},
        {"Service": "bda-hive-metastore", "Image": "Dockerfile.hive (Hive 4.0.0)", "Ports": "9083", "Role": "Thrift Metastore Service + Postgres JDBC"},
        {"Service": "bda-hiveserver2", "Image": "Dockerfile.hive (Hive 4.0.0)", "Ports": "10000, 10002", "Role": "Beeline JDBC & HiveServer2 Web UI"},
        {"Service": "bda-pig-client", "Image": "Dockerfile.pig (Pig 0.17.0)", "Ports": "—", "Role": "Apache Pig client in MapReduce mode"},
        {"Service": "bda-python-worker", "Image": "Dockerfile.python (Py 3.11)", "Ports": "—", "Role": "Preprocessing, Parquet, Charts & PDF"},
    ])
    st.dataframe(comp_df, use_container_width=True, hide_index=True)

    st.markdown("### Live Docker Service Inspection vs. Historical Evidence")
    c1, c2 = st.columns([1.4, 1])
    with c1:
        live_rows = check_live_docker_containers()
        if live_rows:
            st.success(f"Live Docker query succeeded: {len(live_rows)} `bda-*` containers detected.")
            st.dataframe(pd.DataFrame(live_rows), use_container_width=True, hide_index=True)
        else:
            st.info("Live `docker ps` is unavailable from this runtime context (or containers are stopped). Historical execution evidence remains available below.")
    with c2:
        links_html = "".join(f"<p style='margin:4px 0'><b>{k}:</b> <a href='{v}' target='_blank' style='color:#2dd4bf'>{v}</a></p>" for k, v in WEB_UIS.items())
        info_card("Local Hadoop & Hive Web UIs", links_html + "<p class='ai-subtitle' style='margin-top:8px;font-size:0.8rem'>Accessible when Docker containers are running on this host.</p>")

    st.markdown("### Captured Web UI Screenshots (Historical Execution Evidence)")
    shots = [
        (EVIDENCE_HDFS / "namenode_ui_overview.png", "HDFS NameNode UI (port 9870)"),
        (EVIDENCE_MR / "yarn_resourcemanager_ui.png", "YARN ResourceManager UI (port 8088)"),
        (EVIDENCE_MR / "jobhistory_ui.png", "MapReduce JobHistory UI (port 19888)"),
        (EVIDENCE_HIVE / "hiveserver2_ui.png", "HiveServer2 Web UI (port 10002)"),
    ]
    cols = st.columns(2)
    for idx, (img_p, cap) in enumerate(shots):
        if img_p.exists():
            cols[idx % 2].image(img_p.read_bytes(), caption=cap, use_container_width=True)
