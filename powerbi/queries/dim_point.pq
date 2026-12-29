let
    Source = PostgreSQL.Database("127.0.0.1:5432", "railway_bi", [CreateNavigationProperties = false]),
    Mart = Source{[Schema = "analytics_marts", Item = "dim_point"]}[Data],
    Columns = {
        {"point_key", type text},
        {"ptcarid", type text},
        {"longnamefrench", type text},
        {"longnamedutch", type text},
        {"class_fr", type text},
        {"class_en", type text},
        {"latitude", type number},
        {"longitude", type number},
        {"snapshot_date", type date}
    },
    Selected = Table.SelectColumns(Mart, List.Transform(Columns, each _{0})),
    Typed = Table.TransformColumnTypes(Selected, Columns)
in
    Typed
