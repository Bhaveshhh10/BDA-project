package com.airline.delay;

import org.apache.hadoop.io.Writable;
import java.io.DataInput;
import java.io.DataOutput;
import java.io.IOException;

/**
 * Custom Writable holding partial (sum, count) pairs for mathematically
 * accurate Combiner and Reducer aggregation of arrival delays.
 */
public class DelaySumCountWritable implements Writable {
    private long delaySum;
    private long flightCount;

    public DelaySumCountWritable() {
    }

    public DelaySumCountWritable(long delaySum, long flightCount) {
        this.delaySum = delaySum;
        this.flightCount = flightCount;
    }

    public void set(long delaySum, long flightCount) {
        this.delaySum = delaySum;
        this.flightCount = flightCount;
    }

    public long getDelaySum() {
        return delaySum;
    }

    public long getFlightCount() {
        return flightCount;
    }

    @Override
    public void write(DataOutput out) throws IOException {
        out.writeLong(delaySum);
        out.writeLong(flightCount);
    }

    @Override
    public void readFields(DataInput in) throws IOException {
        delaySum = in.readLong();
        flightCount = in.readLong();
    }

    @Override
    public String toString() {
        return delaySum + "\t" + flightCount;
    }
}
