using IncidentDesk;

namespace IncidentDesk.Tests;

// Четыре новых сценария релизного аудита. Исходный набор тестов и
// библиотека IncidentDesk не изменяются.
public class ReleaseAuditTests
{
    private static readonly User ReporterA = new("reporter-a", "alpha", Role.Reporter);
    private static readonly User ReporterB = new("reporter-b", "alpha", Role.Reporter);
    private static readonly User ReporterOther = new("reporter-c", "beta", Role.Reporter);
    private static readonly User ResponderA = new("responder-a", "alpha", Role.Responder);
    private static readonly User CoordinatorA = new("coordinator-a", "alpha", Role.Coordinator);
    private static readonly User Auditor = new("auditor", "audit", Role.Auditor);

    // T05 + T06: список Reporter показывает только собственные инциденты.
    [Fact]
    public void Reporter_list_shows_only_own_incidents_of_the_team()
    {
        var desk = new IncidentDeskService();
        var own = desk.Create(ReporterA, "Payment outage", Severity.Critical);
        var colleague = desk.Create(ReporterB, "Login broken", Severity.Normal);

        var visible = desk.List(ReporterA);

        Assert.Contains(visible, item => item.Id == own.Id);
        Assert.DoesNotContain(visible, item => item.Id == colleague.Id);
    }

    // T18: Auditor не имеет права закрывать инцидент, и после отказа
    // сохранённый инцидент не меняется.
    [Fact]
    public void Auditor_cannot_close_incident_and_incident_stays_unchanged()
    {
        var desk = new IncidentDeskService();
        var incident = desk.Create(ReporterA, "Payment outage", Severity.Critical);
        desk.Assign(CoordinatorA, incident.Id, ResponderA);
        desk.Start(ResponderA, incident.Id);

        var error = Assert.Throws<AccessDeniedException>(() => { desk.Close(Auditor, incident.Id); });

        Assert.Equal("The user is not allowed to perform this action.", error.Message);

        var stored = desk.Get(CoordinatorA, incident.Id);
        Assert.Equal(IncidentStatus.InProgress, stored.Status);
        Assert.Equal(ResponderA.Id, stored.AssignedResponderId);
        Assert.Equal("Payment outage", stored.Title);
    }

    // T11: Reporter переименовывает свой инцидент только в состоянии New.
    [Fact]
    public void Reporter_cannot_rename_incident_after_work_started()
    {
        var desk = new IncidentDeskService();
        var incident = desk.Create(ReporterA, "Payment outage", Severity.Critical);
        desk.Assign(CoordinatorA, incident.Id, ResponderA);
        desk.Start(ResponderA, incident.Id);

        var error = Assert.Throws<InvalidIncidentStateException>(() => { desk.Rename(ReporterA, incident.Id, "Payment outage (urgent)"); });

        Assert.Equal("The incident is not in the required state.", error.Message);

        var stored = desk.Get(ReporterA, incident.Id);
        Assert.Equal("Payment outage", stored.Title);
        Assert.Equal(IncidentStatus.InProgress, stored.Status);
    }

    // T04: Reporter не получает через Get инцидент другого автора
    // той же команды и инцидент чужой команды.
    [Fact]
    public void Reporter_cannot_get_incident_of_another_author()
    {
        var desk = new IncidentDeskService();
        var colleague = desk.Create(ReporterB, "Login broken", Severity.Normal);
        var foreign = desk.Create(ReporterOther, "Database down", Severity.Critical);

        Assert.Throws<AccessDeniedException>(() => { desk.Get(ReporterA, colleague.Id); });
        Assert.Throws<AccessDeniedException>(() => { desk.Get(ReporterA, foreign.Id); });
    }
}
