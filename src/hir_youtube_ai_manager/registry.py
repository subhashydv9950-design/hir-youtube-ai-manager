"""Agent and skill registry validation."""


def validate_registry(registry: dict) -> dict:
    if not isinstance(registry.get("agents"), list) or not isinstance(registry.get("skills"), list):
        raise ValueError("agents and skills must be lists")

    agent_names = {agent.get("name") for agent in registry["agents"] if agent.get("name")}
    skill_names = {skill.get("name") for skill in registry["skills"] if skill.get("name")}
    issues = []
    for agent in registry["agents"]:
        if not agent.get("name") or not agent.get("skills") or not agent.get("status"):
            issues.append("Each agent requires name, skills, and status")
        unknown = set(agent.get("skills", [])) - skill_names
        if unknown:
            issues.append(f"{agent.get('name')} references unknown skills: {', '.join(sorted(unknown))}")
    for skill in registry["skills"]:
        if not skill.get("name") or not skill.get("capability") or not skill.get("providers"):
            issues.append("Each skill requires name, capability, and providers")

    return {
        "status": "valid" if not issues else "blocked",
        "agent_count": len(agent_names),
        "skill_count": len(skill_names),
        "issues": issues,
    }
