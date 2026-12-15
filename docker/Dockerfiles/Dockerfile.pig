FROM apache/hadoop:3.3.6

USER root

ENV PIG_VERSION=0.17.0
ENV PIG_HOME=/opt/pig
ENV HADOOP_HOME=/opt/hadoop
ENV HADOOP_CONF_DIR=/opt/hadoop/etc/hadoop
ENV PATH=$PATH:/opt/pig/bin:/opt/hadoop/bin:/opt/hadoop/sbin

RUN curl -fSL "https://archive.apache.org/dist/pig/pig-${PIG_VERSION}/pig-${PIG_VERSION}.tar.gz" -o /tmp/pig.tar.gz && \
    tar -xzf /tmp/pig.tar.gz -C /opt && \
    mv /opt/pig-${PIG_VERSION} /opt/pig && \
    rm -f /tmp/pig.tar.gz

# Pig 0.17.0 classpath fix for Hadoop 3.3.6
ENV PIG_CLASSPATH=/opt/hadoop/etc/hadoop:/opt/hadoop/share/hadoop/common/*:/opt/hadoop/share/hadoop/common/lib/*:/opt/hadoop/share/hadoop/hdfs/*:/opt/hadoop/share/hadoop/hdfs/lib/*:/opt/hadoop/share/hadoop/mapreduce/*:/opt/hadoop/share/hadoop/mapreduce/lib/*:/opt/hadoop/share/hadoop/yarn/*:/opt/hadoop/share/hadoop/yarn/lib/*

WORKDIR /workspace
ENTRYPOINT ["sleep", "infinity"]
