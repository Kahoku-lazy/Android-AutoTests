import hashlib
import json

from django.db import migrations, models


def _source_base_url(source):
    connection = dict(source.connection or {})
    return str(connection.get("base_url") or connection.get("host") or "")


def _credential_available(value):
    try:
        from agentscope.credential import CredentialFactory

        return CredentialFactory.get_credential_class(value) is not None
    except Exception:
        return False


def _resolve_legacy_credential(provider, api_key_env, base_url):
    provider_text = str(provider or "").strip()
    candidate = f"{provider_text}_credential" if provider_text else ""
    if candidate and _credential_available(candidate):
        return candidate
    key = str(api_key_env or "").upper()
    address = str(base_url or "").lower()
    if "DASHSCOPE" in key or "dashscope" in address:
        return "dashscope_credential"
    if "DEEPSEEK" in key or "deepseek" in address:
        return "deepseek_credential"
    if "OPENAI" in key or "test-llm" in address:
        return "openai_credential"
    return ""


def _legacy_name(provider, api_key_env, base_url):
    raw = json.dumps(
        [str(provider or ""), str(api_key_env or ""), str(base_url or "")],
        ensure_ascii=False,
        separators=(",", ":"),
    )
    return f"legacy-{hashlib.sha256(raw.encode('utf-8')).hexdigest()[:8]}"


def _preflight(apps, schema_editor):
    Config = apps.get_model("model_config", "AIModelConfig")
    Source = apps.get_model("model_config", "AIModelSource")
    sources = {source.name: source for source in Source.objects.all()}
    effective = {}
    conflicts = []
    drift = []
    unresolved = []
    for row in Config.objects.all().order_by("id"):
        name = str(row.source or "")
        source = sources.get(name)
        if source is not None:
            effective_name = name
            if str(row.api_key_env or "") != str(source.api_key_env or "") or str(
                row.base_url or ""
            ) != _source_base_url(source):
                drift.append(f"#{row.id}({name}/{row.model_name})")
        else:
            provider = str(row.provider or "").strip()
            api_key_env = str(row.api_key_env or "")
            base_url = str(row.base_url or "")
            effective_name = _legacy_name(provider, api_key_env, base_url)
            credential_type = _resolve_legacy_credential(provider, api_key_env, base_url)
            if not credential_type:
                unresolved.append(f"#{row.id}({name}/{row.model_name})")
            existing = sources.get(effective_name)
            if existing is not None and (
                str(existing.credential_type or "") != credential_type
                or str(existing.api_key_env or "") != api_key_env
                or _source_base_url(existing) != base_url
            ):
                conflicts.append(f"legacy 名称冲突 {effective_name}")
        key = (effective_name, str(row.model_name or ""))
        if key in effective:
            conflicts.append(f"{effective_name}/{row.model_name}: #{effective[key]} 与 #{row.id}")
        else:
            effective[key] = row.id
    if conflicts:
        raise RuntimeError("模型配置来源迁移冲突：" + "；".join(conflicts))
    if drift:
        raise RuntimeError("模型配置旧连接字段与来源不一致，迁移中止：" + "、".join(drift))
    if unresolved:
        raise RuntimeError("无法确定 legacy 模型配置的凭证类型：" + "、".join(unresolved))


def _ensure_legacy_source(Source, provider, api_key_env, base_url, kinds):
    name = _legacy_name(provider, api_key_env, base_url)
    existing = Source.objects.filter(name=name).first()
    if existing is not None:
        return existing
    credential_type = _resolve_legacy_credential(provider, api_key_env, base_url)
    connection = {"base_url": base_url} if base_url else {}
    return Source.objects.create(
        name=name,
        credential_type=credential_type,
        api_key_env=api_key_env,
        api_key_encrypted="",
        api_key_hint="",
        connection=connection,
        kinds=sorted(kinds),
        sort_order=0,
    )


def _backfill_sources(apps, schema_editor):
    Config = apps.get_model("model_config", "AIModelConfig")
    Source = apps.get_model("model_config", "AIModelSource")
    by_name = {source.name: source for source in Source.objects.all()}
    grouped_kinds = {}
    rows = list(Config.objects.all().order_by("id"))
    for row in rows:
        name = str(row.source_name or "")
        if name in by_name:
            continue
        provider = str(row.provider or "").strip()
        api_key_env = str(row.api_key_env or "")
        base_url = str(row.base_url or "")
        grouped_kinds.setdefault((provider, api_key_env, base_url), set()).add(
            str(row.model_kind or "chat")
        )
    for key, kinds in grouped_kinds.items():
        provider, api_key_env, base_url = key
        source = _ensure_legacy_source(Source, provider, api_key_env, base_url, kinds)
        by_name[source.name] = source
    for row in rows:
        name = str(row.source_name or "")
        source = by_name.get(name)
        if source is None:
            provider = str(row.provider or "").strip()
            api_key_env = str(row.api_key_env or "")
            base_url = str(row.base_url or "")
            source = by_name[_legacy_name(provider, api_key_env, base_url)]
        Config.objects.filter(pk=row.pk).update(source_id=source.id)
    if Config.objects.filter(source_id__isnull=True).exists():
        raise RuntimeError("模型配置来源回填后仍有空 source_id")


def _restore_legacy_columns(apps, schema_editor):
    Config = apps.get_model("model_config", "AIModelConfig")
    for row in Config.objects.select_related("source").order_by("id"):
        source = row.source
        if source is None:
            raise RuntimeError(f"模型配置 #{row.id} 缺少来源，无法回滚")
        Config.objects.filter(pk=row.pk).update(
            api_key_env=source.api_key_env,
            base_url=_source_base_url(source),
            source_name=source.name,
        )


def _preflight_reverse(apps, schema_editor):
    Config = apps.get_model("model_config", "AIModelConfig")
    seen = {}
    conflicts = []
    for row in Config.objects.select_related("source").order_by("id"):
        api_key_env = str(row.source.api_key_env or "")
        model_name = str(row.model_name or "")
        key = (api_key_env, model_name)
        if key in seen:
            conflicts.append(f"#{seen[key]} 与 #{row.id}({api_key_env}/{model_name})")
        else:
            seen[key] = row.id
    if conflicts:
        raise RuntimeError(
            "模型配置来源回滚冲突：旧唯一约束 (api_key_env, model_name) 存在重复："
            + "；".join(conflicts)
        )


class Migration(migrations.Migration):
    dependencies = [
        ("model_config", "0005_model_source_secret"),
    ]

    operations = [
        migrations.RunPython(_preflight, migrations.RunPython.noop),
        migrations.RenameField(
            model_name="aimodelconfig",
            old_name="source",
            new_name="source_name",
        ),
        migrations.AddField(
            model_name="aimodelconfig",
            name="source",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=models.deletion.PROTECT,
                related_name="configs",
                to="model_config.aimodelsource",
            ),
        ),
        migrations.RemoveConstraint(
            model_name="aimodelconfig",
            name="uniq_ai_model_config_key_model",
        ),
        migrations.RunPython(_backfill_sources, _restore_legacy_columns),
        migrations.AlterField(
            model_name="aimodelconfig",
            name="source",
            field=models.ForeignKey(
                on_delete=models.deletion.PROTECT,
                related_name="configs",
                to="model_config.aimodelsource",
            ),
        ),
        migrations.AddConstraint(
            model_name="aimodelconfig",
            constraint=models.UniqueConstraint(
                fields=("source", "model_name"),
                name="uniq_ai_model_config_source_model",
            ),
        ),
        migrations.RemoveField(
            model_name="aimodelconfig",
            name="api_key_env",
        ),
        migrations.RemoveField(
            model_name="aimodelconfig",
            name="base_url",
        ),
        migrations.RemoveField(
            model_name="aimodelconfig",
            name="source_name",
        ),
        migrations.RunPython(migrations.RunPython.noop, _preflight_reverse),
    ]
