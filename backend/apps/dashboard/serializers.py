from rest_framework import serializers


class DevicesSerializer(serializers.Serializer):
    online = serializers.IntegerField()
    total = serializers.IntegerField()


class CaseBreakdownItemSerializer(serializers.Serializer):
    project_id = serializers.IntegerField()
    name = serializers.CharField()
    total = serializers.IntegerField()


class CasesSerializer(serializers.Serializer):
    total = serializers.IntegerField()
    breakdown = CaseBreakdownItemSerializer(many=True)


class TotalSerializer(serializers.Serializer):
    total = serializers.IntegerField()


class RunsSerializer(serializers.Serializer):
    active = serializers.IntegerField()
    pending = serializers.IntegerField()


class MetricSerializer(serializers.Serializer):
    today = serializers.IntegerField()
    total = serializers.IntegerField()


class RateMetricSerializer(serializers.Serializer):
    today = serializers.FloatField()
    total = serializers.FloatField()


class DisplayFxSerializer(serializers.Serializer):
    date = serializers.CharField()
    usd_cny = serializers.CharField()


class AiUsageSerializer(serializers.Serializer):
    task_count = MetricSerializer()
    input_tokens = MetricSerializer()
    output_tokens = MetricSerializer()
    total_tokens = MetricSerializer()
    cache_hit_tokens = MetricSerializer()
    cache_hit_rate = RateMetricSerializer()
    avg_tokens_per_task = MetricSerializer()
    deepseek_cost = RateMetricSerializer()
    unpriced_tokens = MetricSerializer()
    display_fx = DisplayFxSerializer()


class ModelDailySeriesSerializer(serializers.Serializer):
    name = serializers.CharField()
    tokens = serializers.ListField(child=serializers.IntegerField())
    cost = serializers.ListField(child=serializers.FloatField())


class AiTokensChartSerializer(serializers.Serializer):
    labels = serializers.ListField(child=serializers.CharField())
    total_tokens = serializers.ListField(child=serializers.IntegerField())
    cache_tokens = serializers.ListField(child=serializers.IntegerField())
    by_model = ModelDailySeriesSerializer(many=True)


class DeepseekCostChartSerializer(serializers.Serializer):
    labels = serializers.ListField(child=serializers.CharField())
    cost = serializers.ListField(child=serializers.FloatField())


class WorkflowProgressItemSerializer(serializers.Serializer):
    name = serializers.CharField()
    done = serializers.IntegerField()
    running = serializers.IntegerField()


class ChartsSerializer(serializers.Serializer):
    ai_tokens = AiTokensChartSerializer()
    deepseek_cost = DeepseekCostChartSerializer()
    workflow_progress = WorkflowProgressItemSerializer(many=True)


class ActivitySerializer(serializers.Serializer):
    type = serializers.CharField()
    action = serializers.CharField()
    time = serializers.CharField()
    status = serializers.CharField(required=False)
    detail = serializers.CharField(required=False)


class DashboardStatsSerializer(serializers.Serializer):
    devices = DevicesSerializer()
    cases = CasesSerializer()
    assistants = TotalSerializer()
    workflows = TotalSerializer()
    runs = RunsSerializer()
    models = TotalSerializer()
    ai_usage = AiUsageSerializer()
    charts = ChartsSerializer()
    recent_activities = ActivitySerializer(many=True)
    last_updated = serializers.CharField()
    system_status = serializers.CharField()
