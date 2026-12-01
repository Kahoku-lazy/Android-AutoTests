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


class ExecutionChartSerializer(serializers.Serializer):
    labels = serializers.ListField(child=serializers.CharField())
    success = serializers.ListField(child=serializers.IntegerField())
    failed = serializers.ListField(child=serializers.IntegerField())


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


class TodayUsageCurrentSerializer(serializers.Serializer):
    hour = serializers.FloatField()
    tokens = serializers.IntegerField()
    cost = serializers.FloatField()


class TodayUsageChartSerializer(serializers.Serializer):
    tokens = serializers.ListField(child=serializers.IntegerField(allow_null=True))
    cost = serializers.ListField(child=serializers.FloatField(allow_null=True))
    current = TodayUsageCurrentSerializer(allow_null=True)


class ChartsSerializer(serializers.Serializer):
    execution = ExecutionChartSerializer()
    ai_tokens = AiTokensChartSerializer()
    deepseek_cost = DeepseekCostChartSerializer()
    today_usage = TodayUsageChartSerializer()


class ExecutionSummarySerializer(serializers.Serializer):
    passed = serializers.IntegerField()
    failed = serializers.IntegerField()


class RecentTaskSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    title = serializers.CharField()
    case_label = serializers.CharField()
    status = serializers.CharField()
    time = serializers.CharField()


class ActivitySerializer(serializers.Serializer):
    type = serializers.CharField()
    action = serializers.CharField()
    time = serializers.CharField()
    detail = serializers.CharField(required=False)


class OpsSerializer(serializers.Serializer):
    users = serializers.IntegerField()
    models = serializers.IntegerField()


class DashboardStatsSerializer(serializers.Serializer):
    devices = DevicesSerializer()
    cases = CasesSerializer()
    assistants = TotalSerializer()
    workflows = TotalSerializer()
    runs = RunsSerializer()
    ai_usage = AiUsageSerializer()
    charts = ChartsSerializer()
    execution_summary = ExecutionSummarySerializer()
    recent_tasks = RecentTaskSerializer(many=True)
    recent_activities = ActivitySerializer(many=True)
    last_updated = serializers.CharField()
    system_status = serializers.CharField()
    ops = OpsSerializer(required=False)
