import code4goal.antony.resumeparser.ResumeParserProgram;
import java.io.PrintStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;
import java.util.stream.Stream;
import org.json.simple.JSONObject;
import org.json.simple.parser.JSONParser;

public class GateBench {
    private static final List<String> SUPPORTED =
            Arrays.asList("name", "email", "links", "titles", "companies", "dates", "skills");

    public static void main(String[] args) throws Exception {
        PrintStream stdout = System.out;
        System.setOut(System.err);
        String line = JSONObject.toJSONString(singleton("gate", evaluate(args[0])));
        stdout.write((line + "\n").getBytes(StandardCharsets.UTF_8));
        stdout.flush();
        System.exit(0);
    }

    private static Map<String, Object> evaluate(String input) {
        try {
            return success(mapFields(parse(input)));
        } catch (Exception | Error problem) {
            problem.printStackTrace();
            return failure(problem);
        }
    }

    private static Map<String, Object> parse(String input) throws Exception {
        Path directory = Files.createTempDirectory("gate");
        Path resume = Files.copy(Paths.get(input), directory.resolve("resume.pdf"));
        Path output = directory.resolve("resume.json");
        ResumeParserProgram.main(new String[] {resume.toString(), output.toString()});
        if (!Files.exists(output)) {
            throw new IllegalStateException("parser wrote no output, its stack trace is on stderr");
        }
        String json = new String(Files.readAllBytes(output), StandardCharsets.UTF_8);
        System.err.println("RAW " + json);
        return object(new JSONParser().parse(json));
    }

    private static Map<String, Object> mapFields(Map<String, Object> parsed) {
        Map<String, Object> basics = object(parsed.get("basics"));
        List<Map<String, Object>> work = objects(parsed.get("work_experience"));
        Map<String, Object> fields = new LinkedHashMap<>();
        fields.put("name", fullName(object(basics.get("name"))));
        fields.put("email", strings(basics.get("email")).stream().findFirst().orElse(""));
        fields.put("links", strings(basics.get("url")));
        fields.put("schools", new ArrayList<>());
        fields.put("degrees", new ArrayList<>());
        fields.put("titles", concat(values(basics, "title"), collect(work, "jobtitle")));
        fields.put("companies", collect(work, "organization"));
        fields.put("dates", collect(work, "date_start", "date_end"));
        fields.put("projects", new ArrayList<>());
        fields.put("skills", sectionTexts(objects(parsed.get("skills"))));
        return fields;
    }

    private static String fullName(Map<String, Object> name) {
        return String.join(" ", values(name, "firstName", "middleName", "surname"));
    }

    private static List<String> sectionTexts(List<Map<String, Object>> sections) {
        return sections.stream()
                .flatMap(section -> section.values().stream())
                .map(String::valueOf)
                .collect(Collectors.toList());
    }

    private static List<String> collect(List<Map<String, Object>> entries, String... keys) {
        return entries.stream()
                .flatMap(entry -> values(entry, keys).stream())
                .collect(Collectors.toList());
    }

    private static List<String> values(Map<String, Object> source, String... keys) {
        return Stream.of(keys)
                .filter(source::containsKey)
                .map(key -> String.valueOf(source.get(key)))
                .collect(Collectors.toList());
    }

    private static List<String> concat(List<String> first, List<String> second) {
        return Stream.concat(first.stream(), second.stream()).collect(Collectors.toList());
    }

    private static List<String> strings(Object value) {
        return list(value).stream().map(String::valueOf).collect(Collectors.toList());
    }

    private static List<Map<String, Object>> objects(Object value) {
        return list(value).stream().map(GateBench::object).collect(Collectors.toList());
    }

    private static List<?> list(Object value) {
        return value == null ? new ArrayList<>() : (List<?>) value;
    }

    @SuppressWarnings("unchecked")
    private static Map<String, Object> object(Object value) {
        return value == null ? new LinkedHashMap<>() : (Map<String, Object>) value;
    }

    private static Map<String, Object> success(Map<String, Object> fields) {
        Map<String, Object> result = singleton("kind", "fields");
        result.put("fields", fields);
        result.put("supported", SUPPORTED);
        return result;
    }

    private static Map<String, Object> failure(Throwable problem) {
        Map<String, Object> result = singleton("kind", "error");
        result.put("error", problem.toString());
        return result;
    }

    private static Map<String, Object> singleton(String key, Object value) {
        Map<String, Object> result = new LinkedHashMap<>();
        result.put(key, value);
        return result;
    }
}
