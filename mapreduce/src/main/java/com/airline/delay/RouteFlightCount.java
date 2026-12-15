package com.airline.delay;

import org.apache.hadoop.conf.Configuration;
import org.apache.hadoop.conf.Configured;
import org.apache.hadoop.fs.Path;
import org.apache.hadoop.io.LongWritable;
import org.apache.hadoop.io.Text;
import org.apache.hadoop.mapreduce.Job;
import org.apache.hadoop.mapreduce.Mapper;
import org.apache.hadoop.mapreduce.Reducer;
import org.apache.hadoop.mapreduce.lib.input.FileInputFormat;
import org.apache.hadoop.mapreduce.lib.output.FileOutputFormat;
import org.apache.hadoop.util.Tool;
import org.apache.hadoop.util.ToolRunner;

import java.io.IOException;

/**
 * MapReduce Job 2: Flight count per route (Origin + Dest) per Year and Month.
 */
public class RouteFlightCount extends Configured implements Tool {

    public enum RouteCounters {
        HEADER_RECORDS,
        PROCESSED_FLIGHT_RECORDS,
        VALID_RECORDS,
        INVALID_RECORDS
    }

    public static class RouteMapper
            extends Mapper<LongWritable, Text, Text, LongWritable> {

        private final Text outKey = new Text();
        private static final LongWritable ONE = new LongWritable(1L);

        @Override
        protected void map(LongWritable key, Text value, Context context)
                throws IOException, InterruptedException {
            String line = value.toString();
            if (line == null || line.isEmpty()) {
                return;
            }
            if (line.startsWith("Year,")) {
                context.getCounter(RouteCounters.HEADER_RECORDS).increment(1);
                return;
            }

            context.getCounter(RouteCounters.PROCESSED_FLIGHT_RECORDS).increment(1);

            String[] cols = line.split(",", -1);
            if (cols.length < 29) {
                context.getCounter(RouteCounters.INVALID_RECORDS).increment(1);
                return;
            }

            String year = cols[0].trim();
            String month = cols[1].trim();
            String origin = cols[16].trim();
            String dest = cols[17].trim();

            if (year.isEmpty() || month.isEmpty() || origin.isEmpty() || dest.isEmpty()
                    || year.equalsIgnoreCase("NA") || origin.equalsIgnoreCase("NA")
                    || dest.equalsIgnoreCase("NA")) {
                context.getCounter(RouteCounters.INVALID_RECORDS).increment(1);
                return;
            }

            try {
                int y = Integer.parseInt(year);
                int m = Integer.parseInt(month);
                outKey.set(origin + "-" + dest + "\t" + y + "\t" + m);
                context.write(outKey, ONE);
                context.getCounter(RouteCounters.VALID_RECORDS).increment(1);
            } catch (NumberFormatException e) {
                context.getCounter(RouteCounters.INVALID_RECORDS).increment(1);
            }
        }
    }

    public static class RouteCountReducer
            extends Reducer<Text, LongWritable, Text, LongWritable> {

        private final LongWritable result = new LongWritable();

        @Override
        protected void reduce(Text key, Iterable<LongWritable> values, Context context)
                throws IOException, InterruptedException {
            long sum = 0L;
            for (LongWritable val : values) {
                sum += val.get();
            }
            result.set(sum);
            context.write(key, result);
        }
    }

    @Override
    public int run(String[] args) throws Exception {
        if (args.length < 2) {
            System.err.println("Usage: RouteFlightCount <input_path> <output_path> [num_reducers]");
            return -1;
        }

        Configuration conf = getConf();
        Job job = Job.getInstance(conf, "Flight Count per Route per Month");
        job.setJarByClass(RouteFlightCount.class);

        job.setMapperClass(RouteMapper.class);
        job.setCombinerClass(RouteCountReducer.class);
        job.setReducerClass(RouteCountReducer.class);

        job.setOutputKeyClass(Text.class);
        job.setOutputValueClass(LongWritable.class);

        int numReducers = (args.length >= 3) ? Integer.parseInt(args[2]) : 2;
        job.setNumReduceTasks(numReducers);

        FileInputFormat.addInputPath(job, new Path(args[0]));
        FileOutputFormat.setOutputPath(job, new Path(args[1]));

        return job.waitForCompletion(true) ? 0 : 1;
    }

    public static void main(String[] args) throws Exception {
        int exitCode = ToolRunner.run(new Configuration(), new RouteFlightCount(), args);
        System.exit(exitCode);
    }
}
