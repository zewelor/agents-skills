# Home Assistant custom integrations

Check the project's agent instructions and client configuration first.
The [integration blueprint](https://github.com/jpawlowski/ha-integration-blueprint)
already directs agents to [HA Custom Integration skills (HACI)](https://github.com/jpawlowski/ha-custom-integration-skills).
Reuse that setup where present. Otherwise, consider only the HACI plugins
relevant to the project.

For an authorized HACI installation, follow the upstream instructions for
the chosen client instead of the [shared copy commands](project-skills.md#install-and-verify-selected-skills).
Verify the skills in a fresh session.

Consult individual [Home Assistant Core skills](https://github.com/home-assistant/core/tree/dev/.claude/skills)
for integration patterns or quality checks. Check their advice against
the project's supported Home Assistant versions and custom component layout.
