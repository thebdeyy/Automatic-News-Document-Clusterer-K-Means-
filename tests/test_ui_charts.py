"""Focused checks for the display-only cluster chart helpers."""

from ui.charts import cluster_map_figure, sse_figure


def _history():
    return [
        {
            "centroids": [(0.0, 0.0)],
            "labels": [0],
            "sse": 10.0,
        },
        {
            "centroids": [(1.0, 2.0)],
            "labels": [0],
            "sse": 4.0,
        },
    ]


def test_cluster_map_uses_real_iteration_history_for_frames_and_slider():
    documents = [
        {
            "title": '<script>alert("x")</script>',
            "category": "<b>Health</b>",
            "x": 1.0,
            "y": 2.0,
        }
    ]

    figure = cluster_map_figure(documents, _history())

    assert len(figure.frames) == 2
    assert figure.data[0].name == "Cluster 1"
    assert figure.data[0].showlegend is True
    assert figure.frames[1].data[1].x == (1.0,)
    assert len(figure.layout.sliders[0].steps) == 2
    assert "&lt;script&gt;" in figure.data[0].text[0]
    assert "&lt;b&gt;Health&lt;/b&gt;" in figure.data[0].text[0]
    assert "<script>" not in figure.data[0].text[0]


def test_static_cluster_map_uses_last_iteration_without_frames():
    figure = cluster_map_figure(
        [{"title": "One", "category": None, "x": 0.0, "y": 0.0}],
        _history(),
        animate=False,
    )

    assert len(figure.frames) == 0
    assert figure.data[1].x == (1.0,)


def test_sse_chart_tracks_each_iteration():
    figure = sse_figure(_history())

    assert list(figure.data[0].x) == [0, 1]
    assert list(figure.data[0].y) == [10.0, 4.0]
