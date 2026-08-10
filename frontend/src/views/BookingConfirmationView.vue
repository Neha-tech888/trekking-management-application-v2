<template>

<div class="container py-5">


<h2>
Confirm Booking
</h2>



<div class="card shadow-sm mt-4">


<div class="card-body">


<h4>
{{trek.name}}
</h4>


<p>
Location:
{{trek.location}}
</p>


<p>
Duration:
{{trek.duration_days}} days
</p>


<p>
Starting:
{{trek.start_date}}
</p>



<button
class="btn btn-success"
@click="confirmBooking"
>
Confirm Booking
</button>



</div>


</div>


</div>

</template>



<script>

import api from "../services/api";


export default{


data(){

return{

trek:{}

}

},



created(){

this.loadTrek();

},



methods:{


async loadTrek(){


const id =
this.$route.query.trek_id;


const response =
await api.get(`/trekker/treks/${id}`);


this.trek=response.data.trek;


},



async confirmBooking(){


await api.post(`/trekker/bookings/${this.trek.id}`);



alert(
"Booking Successful"
);



this.$router.push(
"/trekker/bookings"
);


}


}


}


</script>