from django.db import models

class Base(models.Model):
    class Meta:
        abstract = True

class LGA(Base):
    uniqueid = models.AutoField(primary_key=True)
    lga_id = models.IntegerField()
    lga_name = models.CharField(max_length=50)
    state_id = models.IntegerField()
    class Meta: managed, db_table = False, "lga"

class Ward(Base):
    uniqueid = models.AutoField(primary_key=True)
    ward_id = models.IntegerField()
    ward_name = models.CharField(max_length=50)
    lga_id = models.IntegerField()
    ward_description = models.TextField(null=True)
    class Meta: managed, db_table = False, "ward"

class PollingUnit(Base):
    uniqueid = models.AutoField(primary_key=True)
    polling_unit_id = models.IntegerField()
    ward_id = models.IntegerField()
    lga_id = models.IntegerField()
    uniquewardid = models.IntegerField(null=True)
    polling_unit_number = models.CharField(max_length=50, null=True)
    polling_unit_name = models.CharField(max_length=50, null=True)
    entered_by_user = models.CharField(max_length=50, null=True)
    date_entered = models.DateTimeField(null=True)
    user_ip_address = models.CharField(max_length=50, null=True)
    class Meta: managed, db_table = False, "polling_unit"

class Party(Base):
    partyid = models.CharField(max_length=11)
    class Meta: managed, db_table = False, "party"

class PUResult(Base):
    result_id = models.AutoField(primary_key=True)
    polling_unit_uniqueid = models.CharField(max_length=50)
    party_abbreviation = models.CharField(max_length=4)
    party_score = models.IntegerField()
    entered_by_user = models.CharField(max_length=50)
    date_entered = models.DateTimeField()
    user_ip_address = models.CharField(max_length=50)
    class Meta: managed, db_table = False, "announced_pu_results"

class LGAResult(Base):
    result_id = models.AutoField(primary_key=True)
    lga_name = models.CharField(max_length=50)   # actually holds lga_id
    party_abbreviation = models.CharField(max_length=4)
    party_score = models.IntegerField()
    class Meta: managed, db_table = False, "announced_lga_results"
