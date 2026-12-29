let
    Source = PostgreSQL.Database("127.0.0.1:5432", "railway_bi", [CreateNavigationProperties = false]),
    Mart = Source{[Schema = "analytics_marts", Item = "dim_date"]}[Data],
    Columns = {
        {"calendar_date", type date},
        {"year", Int64.Type},
        {"quarter", Int64.Type},
        {"month", Int64.Type},
        {"isoyear", Int64.Type},
        {"week", Int64.Type},
        {"isodow", Int64.Type},
        {"is_weekend", type logical}
    },
    Selected = Table.SelectColumns(Mart, List.Transform(Columns, each _{0})),
    Typed = Table.TransformColumnTypes(Selected, Columns),
    WithDay = Table.AddColumn(Typed, "weekday_name", each Date.DayOfWeekName([calendar_date], "fr-BE"), type text)
in
    WithDay
