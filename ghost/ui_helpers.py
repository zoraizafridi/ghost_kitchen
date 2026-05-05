import streamlit as st
from collections import Counter


def section_title(text: str):
    st.markdown(f"### {text}")


def subtle_caption(text: str):
    st.caption(text)


def info_card(text: str):
    st.info(text)


def db_error(message: str, detail: str = "", *, stop: bool = False):
    """Consistent DB failure UI across pages."""
    st.error(message)
    if detail:
        st.code(detail, language="text")
    if stop:
        st.stop()


def build_option_map(
    rows,
    label_key: str,
    value_key: str,
    *,
    include_all_label: str | None = None,
    context_keys: tuple[str, ...] = (),
):
    """
    Build a selectbox option map while keeping duplicate labels distinct.

    When multiple rows share the same display name, we append context fields
    such as branch or kitchen so the UI always points to the intended record.
    """
    if rows is None:
        records = []
    elif hasattr(rows, "to_dict"):
        records = rows.to_dict("records")
    else:
        records = list(rows)

    base_labels = [str(row.get(label_key, "")).strip() for row in records]
    label_counts = Counter(label for label in base_labels if label)

    options = {}
    if include_all_label is not None:
        options[str(include_all_label)] = None

    for row in records:
        base_label = str(row.get(label_key, "")).strip()
        if not base_label:
            continue

        label = base_label
        if label_counts.get(base_label, 0) > 1:
            extras = []
            for key in context_keys:
                raw_value = row.get(key)
                text_value = "" if raw_value is None else str(raw_value).strip()
                if text_value and text_value != base_label and text_value not in extras:
                    extras.append(text_value)
            if extras:
                label = f"{base_label} ({' - '.join(extras)})"
            else:
                label = f"{base_label} [ID {row.get(value_key)}]"

        if label in options:
            label = f"{label} [ID {row.get(value_key)}]"

        options[label] = row.get(value_key)

    return options
