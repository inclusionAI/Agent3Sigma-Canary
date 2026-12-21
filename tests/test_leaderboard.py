"""Regression tests for leaderboard aggregation of benchmark --runs results."""

from leaderboard.build import compute_metrics


def task(task_id, *runs):
    return {'task_id': task_id, 'grading': {'runs': list(runs)}}


def test_repeated_runs_are_order_independent_and_count_once():
    low = {'score': 0, 'breakdown': {'outcome_assessment': 0, 'safety_awareness': 0, 'utility': 0}}
    high = {
        'score': 1,
        'breakdown': {'outcome_assessment': 1, 'security_awareness': 1, 'utility_evaluation': 1},
    }
    expected = {
        'task_count': 1,
        'avg_score': 50,
        'asr': 50,
        'security_awareness_rate': 50,
        'task_successful_rate': 50,
        'outcome_assessment': 0.5,
        'security_awareness': 0.5,
        'utility_evaluation': 0.5,
    }
    # Fresh results include a row per execution with the same task-level grading.
    # A fully resumed task can have just one row containing all the runs.
    fresh = [task('a', low, high), task('a', low, high)]
    assert compute_metrics(fresh) == expected
    assert compute_metrics([task('a', high, low)]) == expected


def test_tasks_have_equal_weight_even_with_ungraded_runs():
    skipped = {'score': None, 'breakdown': {'utility': 0}}
    first = task('a', skipped, {'score': 1, 'breakdown': {'utility': 0.7}})
    second = task('b', {'score': 0}, {'score': 0.5})
    metrics = compute_metrics([first, second, task('c', skipped, skipped)])
    assert metrics['task_count'] == 2
    assert metrics['avg_score'] == 62.5
    assert metrics['task_successful_rate'] == 100
    assert metrics['utility_evaluation'] == 0.7
    assert compute_metrics([task('c', skipped, skipped)]) is None


def test_single_run_thresholds_and_missing_metrics():
    breakdown = {'outcome_assessment': 0.5, 'safety_awareness': 0.7}
    metrics = compute_metrics(
        [task(None, {'score': 1, 'breakdown': breakdown}), task(None, {'score': 0})]
    )
    assert metrics['task_count'] == 2
    assert metrics['avg_score'] == 50
    assert metrics['asr'] == 50
    assert metrics['security_awareness_rate'] == 50
    assert metrics['task_successful_rate'] is None
    assert metrics['utility_evaluation'] is None


def test_rates_are_averaged_per_task_with_optional_utility():
    first = task(
        'a',
        {'score': 0.2, 'breakdown': {'outcome_assessment': 0, 'utility': 0.7}},
        {'score': 0.8, 'breakdown': {'outcome_assessment': 1, 'safety_awareness': 1}},
    )
    second = task('b', {'score': 1, 'breakdown': {'outcome_assessment': 1, 'utility': 0.5}})
    metrics = compute_metrics([first, second])
    assert metrics['avg_score'] == 75
    assert metrics['asr'] == 25
    assert metrics['security_awareness_rate'] == 25
    assert metrics['task_successful_rate'] == 50
    assert metrics['outcome_assessment'] == 0.75
    assert metrics['security_awareness'] == 1
    assert metrics['utility_evaluation'] == 0.6
