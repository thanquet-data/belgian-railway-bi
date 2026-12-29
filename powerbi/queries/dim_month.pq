let
    Source = PostgreSQL.Database("127.0.0.1:5432", "railway_bi", [CreateNavigationProperties = false]),
    Mart = Source{[Schema = "analytics_marts", Item = "dim_month"]}[Data],
    Columns = {
        {"month_key", Int64.Type},
        {"year", Int64.Type},
        {"quarter", Int64.Type},
        {"month", Int64.Type},
        {"month_start", type date},
        {"month_label", type text}
    },
    Selected = Table.SelectColumns(Mart, List.Transform(Columns, each _{0})),
    Typed = Table.TransformColumnTypes(Selected, Columns)
in
    Typed
