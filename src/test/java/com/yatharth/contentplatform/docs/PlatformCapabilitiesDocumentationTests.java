package com.yatharth.contentplatform.docs;

import org.junit.jupiter.api.Test;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.LinkedHashSet;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

import static org.assertj.core.api.Assertions.assertThat;

class PlatformCapabilitiesDocumentationTests {

    private static final Pattern CONTROL_ACTION = Pattern.compile(
            "action\\s*==\\s*\"([^\"]+)\""
    );
    private static final Pattern MEDIA_ROUTE = Pattern.compile(
            "@app\\.(get|post|put|delete|patch)\\(\\s*[\"']([^\"']+)[\"']"
    );

    @Test
    void capabilityIndexDocumentsAllControlActionsAndMediaWorkerRoutes()
            throws IOException {
        Path root = repositoryRoot();

        String controlAgent = Files.readString(
                root.resolve("control-agent/app.py")
        );
        String mediaWorker = Files.readString(
                root.resolve("media-worker/app/main.py")
        );
        String capabilities = Files.readString(
                root.resolve("docs/PLATFORM_CAPABILITIES.md")
        );

        Set<String> actions = matches(
                CONTROL_ACTION,
                controlAgent,
                matcher -> matcher.group(1)
        );
        Set<String> routes = matches(
                MEDIA_ROUTE,
                mediaWorker,
                matcher -> matcher.group(1).toUpperCase()
                        + " "
                        + matcher.group(2)
        );

        assertThat(actions)
                .as("control-agent actions discovered from app.py")
                .isNotEmpty();
        assertThat(routes)
                .as("media-worker routes discovered from main.py")
                .isNotEmpty();

        for (String action : actions) {
            assertThat(capabilities)
                    .as("capability index must document control action %s", action)
                    .contains("`" + action + "`");
        }

        for (String route : routes) {
            assertThat(capabilities)
                    .as("capability index must document media-worker route %s", route)
                    .contains("`" + route + "`");
        }
    }

    @Test
    void startupDocumentsRequireTheCapabilityIndex() throws IOException {
        Path root = repositoryRoot();

        String agents = Files.readString(root.resolve("AGENTS.md"));
        String continuity = Files.readString(
                root.resolve("docs/PROJECT_CONTINUITY.md")
        );
        String context = Files.readString(
                root.resolve("docs/PROJECT_CONTEXT.md")
        );

        assertThat(agents)
                .contains("docs/PLATFORM_CAPABILITIES.md");
        assertThat(continuity)
                .contains("docs/PLATFORM_CAPABILITIES.md");
        assertThat(context)
                .contains("docs/PLATFORM_CAPABILITIES.md");
    }


    @Test
    void startupAndCompletionDocumentsRequireFutureScope() throws IOException {
        Path root = repositoryRoot();

        String agents = Files.readString(root.resolve("AGENTS.md"));
        String continuity = Files.readString(
                root.resolve("docs/PROJECT_CONTINUITY.md")
        );
        String futureScope = Files.readString(
                root.resolve("docs/FUTURE_SCOPE.md")
        );

        assertThat(agents)
                .contains("docs/FUTURE_SCOPE.md")
                .contains("review it again before declaring substantive work complete");
        assertThat(continuity)
                .contains("docs/FUTURE_SCOPE.md")
                .contains("future-scope review")
                .contains("is mandatory");
        assertThat(futureScope)
                .contains("mandatory end-of-work checkpoint");
    }


    @Test
    void creativeSessionsRequireDurableIdeaBacklog() throws IOException {
        Path root = repositoryRoot();

        String agents = Files.readString(root.resolve("AGENTS.md"));
        String continuity = Files.readString(
                root.resolve("docs/PROJECT_CONTINUITY.md")
        );
        String workflow = Files.readString(
                root.resolve("docs/ANIME_SHORT_CREATIVE_WORKFLOW.md")
        );
        String backlog = Files.readString(
                root.resolve("docs/SHORT_IDEA_BACKLOG.md")
        );

        assertThat(agents)
                .contains("docs/SHORT_IDEA_BACKLOG.md");
        assertThat(continuity)
                .contains("docs/SHORT_IDEA_BACKLOG.md");
        assertThat(workflow)
                .contains("docs/SHORT_IDEA_BACKLOG.md");
        assertThat(backlog)
                .contains("Mandatory process")
                .contains("Status:")
                .contains("YouTube-performance hypothesis:");
    }

    private Set<String> matches(
            Pattern pattern,
            String value,
            java.util.function.Function<Matcher, String> mapper
    ) {
        Matcher matcher = pattern.matcher(value);
        Set<String> values = new LinkedHashSet<>();
        while (matcher.find()) {
            values.add(mapper.apply(matcher));
        }
        return values;
    }

    private Path repositoryRoot() {
        Path candidate = Path.of(
                System.getProperty("user.dir", ".")
        ).toAbsolutePath().normalize();

        while (candidate != null) {
            if (Files.isRegularFile(candidate.resolve("pom.xml"))
                    && Files.isRegularFile(
                            candidate.resolve("control-agent/app.py")
                    )
                    && Files.isRegularFile(
                            candidate.resolve("docs/PLATFORM_CAPABILITIES.md")
                    )) {
                return candidate;
            }
            candidate = candidate.getParent();
        }

        String basedir = System.getProperty("basedir");
        if (basedir != null && !basedir.isBlank()) {
            Path root = Path.of(basedir).toAbsolutePath().normalize();
            if (Files.isRegularFile(root.resolve("pom.xml"))
                    && Files.isRegularFile(
                            root.resolve("control-agent/app.py")
                    )) {
                return root;
            }
        }

        throw new IllegalStateException(
                "Could not locate Content Platform repository root"
        );
    }
}
