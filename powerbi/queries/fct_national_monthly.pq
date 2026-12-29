let
    Source = PostgreSQL.Database("127.0.0.1:5432", "railway_bi", [CreateNavigationProperties = false]),
    Mart = Source{[Schema = "analytics_marts", Item = "fct_national_monthly"]}[Data],
    Columns = {
        {"month_key", Int64.Type},
        {"reg", Int64.Type},
        {"tel", Int64.Type},
        {"reg_neutr", Int64.Type},
        {"min_rt", Int64.Type},
        {"reg_ytd", Int64.Type},
        {"tel_ytd", Int64.Type},
        {"reporting_month", type date},
        {"regelmaat", type number},
        {"regelmaatneutralisatie", type number},
        {"regelmaat_ytd", type number}
    },
    Selected = Table.SelectColumns(Mart, List.Transform(Columns, each _{0})),
    Typed = Table.TransformColumnTypes(Selected, Columns)
in
    Typed
