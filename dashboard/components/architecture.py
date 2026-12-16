"""Architecture and execution-flow diagram helpers."""

import streamlit as st


def render_pipeline_graphviz() -> None:
    dot = """
    digraph Pipeline {
        rankdir=LR;
        bgcolor="transparent";
        node [shape=box, style="filled,rounded", fontname="Inter", fontsize=11, color="#2a4066", fillcolor="#152038", fontcolor="#eef2f8", margin="0.16,0.1"];
        edge [color="#38bdf8", penwidth=1.4];

        raw [label="Raw Data\\n2006–2008 .csv.bz2\\n+ carriers/airports"];
        prep [label="Python Preprocessing\\nClean + 1% Sample\\n+ Snappy Parquet"];
        hdfs [label="HDFS Storage\\nNameNode + 2 DataNodes\\n(/airline/...)"];
        mr [label="Java MapReduce\\nCarrierDelayAvg\\nRouteFlightCount"];
        pig [label="Apache Pig 0.17\\nCancellations, Joins\\n& Route Delays"];
        hive [label="Apache Hive 4.0\\n28-Partition Parquet\\n& Queries A–F"];
        viz [label="Results & Analytics\\nCSV/TSV, 5 Charts\\nPDF & Dashboard"];

        raw -> prep -> hdfs;
        hdfs -> mr -> viz;
        hdfs -> pig -> viz;
        hdfs -> hive -> viz;
    }
    """
    st.graphviz_chart(dot, use_container_width=True)


def render_mr_flow_graphviz(job_title: str, mapper_out: str, combiner_desc: str, partitioner_desc: str, reducer_out: str) -> None:
    dot = f"""
    digraph MR {{
        rankdir=LR;
        bgcolor="transparent";
        node [shape=box, style="filled,rounded", fontname="Inter", fontsize=10, color="#2a4066", fillcolor="#152038", fontcolor="#eef2f8", margin="0.14,0.08"];
        edge [color="#2dd4bf", penwidth=1.3];

        inp [label="HDFS InputSplit\\n(CSV Lines)"];
        map [label="Mapper\\n{mapper_out}"];
        comb [label="Combiner\\n{combiner_desc}"];
        part [label="Partitioner\\n{partitioner_desc}"];
        shuf [label="Shuffle & Sort\\n(Group by Key)"];
        red [label="Reducer\\n{reducer_out}"];
        out [label="HDFS Output\\npart-r-00000/1"];

        inp -> map -> comb -> part -> shuf -> red -> out;
    }}
    """
    st.graphviz_chart(dot, use_container_width=True)
