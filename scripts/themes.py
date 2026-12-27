"""Shared choices for the timeline, renderer and gallery."""

SYSTEMS = {
    "xp": "Windows XP",
    "win7": "Windows 7",
    "win10": "Windows 10",
    "win11": "Windows 11",
}
# Display name, example model, paper, ink, secondary, composer, user, accent, highlight
BOTS = {
    "chatgpt": (
        "ChatGPT",
        "GPT-6.3 Astra",
        "#1d1e20",
        "#f4f4f4",
        "#b3b6ba",
        "#2e3032",
        "#36383b",
        "#59c8a5",
        "#225244",
    ),
    "claude": (
        "Claude",
        "Claude Sonnet",
        "#faf9f5",
        "#322f2a",
        "#706a61",
        "#ffffff",
        "#eeeae1",
        "#c65f39",
        "#f9e3ca",
    ),
    "gemini": (
        "Gemini",
        "Gemini Pro",
        "#ffffff",
        "#1b2636",
        "#596579",
        "#f0f4fa",
        "#e4edfc",
        "#305bce",
        "#deebff",
    ),
}
APPS = ("文件夹", "邮件", "终端", "表格")


def resolve(cfg, override):
    for key, opts, default in [
        ("system", SYSTEMS, "win7"),
        ("assistant", BOTS, "chatgpt"),
    ]:
        cfg.setdefault(key, default)
        if cfg[key] not in opts:
            raise ValueError(f"{key} 请选择 " + ", ".join(opts))
    if "assistant" in override and "model" not in override:
        cfg.pop("model", None)
    cfg["model"] = cfg.get("model") or BOTS[cfg["assistant"]][1]


def task_x(system, kind):
    slots = {"网页": 0, "聊天": 1, "文件夹": 2, "AI": 3}
    return {
        "xp": [133, 207, 281, 355],
        "win7": [94, 155, 216, 277],
        "win10": [93, 153, 213, 273],
        "win11": [581, 641, 701, 761],
    }[system][slots.get(kind, 2)]
