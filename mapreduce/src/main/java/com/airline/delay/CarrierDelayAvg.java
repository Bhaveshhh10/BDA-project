package com.airline.delay;

import org.apache.hadoop.conf.Configuration;
import org.apache.hadoop.conf.Configured;
import org.apache.hadoop.fs.Path;
import org.apache.hadoop.io.LongWritable;
import org.apache.hadoop.io.Text;
import org.apache.hadoop.mapreduce.Job;
import org.apache.hadoop.mapreduce.Mapper;
import org.apache.hadoop.mapreduce.Partitioner;
import org.apache.hadoop.mapreduce.Reducer;
import org.apache.hadoop.mapreduce.lib.input.FileInputFormat;
import org.apache.hadoop.mapreduce.lib.output.FileOutputFormat;
import org.apache.hadoop.util.Tool;
import org.apache.hadoop.util.ToolRunner;

import java.io.IOException;
import java.util.Locale;

/**
 * MapReduce Job 1: Average arrival delay per airline carrier.
 * Uses a Combiner with (sum, count) pairs, a custom alphabetical range Partitioner,
 * and custom counters for data quality tracking.
 */
public class CarrierDelayAvg extends Configured implements Tool {

    public enum FlightCounters {
        HEADER_RECORDS,
        PROCESSED_FLIGHT_RECORDS,
        VALID_RECORDS,
        INVALID_RECORDS,
        MISSING_DELAY_VALUES
    }

    public static class CarrierDelayMapper
            extends Mapper<LongWritable, Text, Text, DelaySumCountWritable> {

        private final Text outCarrier = new Text();
        private final DelaySumCountWritable outValue = new DelaySumCountWritable();

        @Override
        protected void map(LongWritable key, Text value, Context context)
                throws IOException, InterruptedException {
            String line = value.toString();
            if (line == null || line.isEmpty()) {
                return;
            }
            if (line.startsWith("Year,")) {
                context.getCounter(FlightCounters.HEADER_RECORDS).increment(1);
                return;
            }

            context.getCounter(FlightCounters.PROCESSED_FLIGHT_RECORDS).increment(1);

            String[] cols = line.split(",", -1);
            if (cols.length < 29) {
                context.getCounter(FlightCounters.INVALID_RECORDS).increment(1);
                return;
            }

            String carrier = cols[8].trim();
            String arrDelayStr = cols[14].trim();

            if (carrier.isEmpty() || carrier.equalsIgnoreCase("NA")) {
                context.getCounter(FlightCounters.INVALID_RECORDS).increment(1);
                return;
            }

            if (arrDelayStr.isEmpty() || arrDelayStr.equalsIgnoreCase("NA")) {
                context.getCounter(FlightCounters.MISSING_DELAY_VALUES).increment(1);
                return;
            }

            try {
                // Handle both integer strings ("16") and float strings ("16.0")
                long arrDelay = (long) Math.round(Double.parseDouble(arrDelayStr));
                outCarrier.set(carrier);
                outValue.set(arrDelay, 1L);
                context.write(outCarrier, outValue);
                context.getCounter(FlightCounters.VALID_RECORDS).increment(1);
            } catch (NumberFormatException e) {
                context.getCounter(FlightCounters.MISSING_DELAY_VALUES).increment(1);
            }
        }
    }

    /**
     * Combiner aggregates partial sums and counts locally before shuffle,
     * preserving mathematical correctness (never averaging intermediate averages).
     */
    public static class DelaySumCountCombiner
            extends Reducer<Text, DelaySumCountWritable, Text, DelaySumCountWritable> {

        private final DelaySumCountWritable combined = new DelaySumCountWritable();

        @Override
        protected void reduce(Text key, Iterable<DelaySumCountWritable> values, Context context)
                throws IOException, InterruptedException {
            long sum = 0L;
            long count = 0L;
            for (DelaySumCountWritable val : values) {
                sum += val.getDelaySum();
                count += val.getFlightCount();
            }
            combined.set(sum, count);
            context.write(key, combined);
        }
    }

    /**
     * Custom Partitioner distributing carriers across reducers alphabetically
     * (A-M to partition 0, N-Z/other to partition 1 when 2+ reducers are used).
     */
    public static class CarrierPartitioner
            extends Partitioner<Text, DelaySumCountWritable> {

        @Override
        public int getPartition(Text key, DelaySumCountWritable value, int numPartitions) {
            if (numPartitions <= 1) {
                return 0;
            }
            String carrier = key.toString();
            if (carrier.isEmpty()) {
                return 0;
            }
            char first = Character.toUpperCase(carrier.charAt(0));
            if (numPartitions == 2) {
                return (first <= 'M') ? 0 : 1;
            }
            return (carrier.hashCode() & Integer.MAX_VALUE) % numPartitions;
        }
    }

    public static class CarrierDelayReducer
            extends Reducer<Text, DelaySumCountWritable, Text, Text> {

        private final Text outResult = new Text();

        @Override
        protected void reduce(Text key, Iterable<DelaySumCountWritable> values, Context context)
                throws IOException, InterruptedException {
            long totalDelay = 0L;
            long validCount = 0L;
            for (DelaySumCountWritable val : values) {
                totalDelay += val.getDelaySum();
                validCount += val.getFlightCount();
            }
            if (validCount > 0) {
                double avgDelay = (double) totalDelay / validCount;
                outResult.set(String.format(Locale.US, "%d\t%d\t%.2f",
                        totalDelay, validCount, avgDelay));
                context.write(key, outResult);
            }
        }
    }

    @Override
    public int run(String[] args) throws Exception {
        if (args.length < 2) {
            System.err.println("Usage: CarrierDelayAvg <input_path> <output_path> [num_reducers]");
            return -1;
        }

        Configuration conf = getConf();
        Job job = Job.getInstance(conf, "Airline Average Arrival Delay per Carrier");
        job.setJarByClass(CarrierDelayAvg.class);

        job.setMapperClass(CarrierDelayMapper.class);
        job.setCombinerClass(DelaySumCountCombiner.class);
        job.setPartitionerClass(CarrierPartitioner.class);
        job.setReducerClass(CarrierDelayReducer.class);

        job.setMapOutputKeyClass(Text.class);
        job.setMapOutputValueClass(DelaySumCountWritable.class);
        job.setOutputKeyClass(Text.class);
        job.setOutputValueClass(Text.class);

        int numReducers = (args.length >= 3) ? Integer.parseInt(args[2]) : 2;
        job.setNumReduceTasks(numReducers);

        FileInputFormat.addInputPath(job, new Path(args[0]));
        FileOutputFormat.setOutputPath(job, new Path(args[1]));

        return job.waitForCompletion(true) ? 0 : 1;
    }

    public static void main(String[] args) throws Exception {
        int exitCode = ToolRunner.run(new Configuration(), new CarrierDelayAvg(), args);
        System.exit(exitCode);
    }
}
